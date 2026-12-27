"""Zrodlo asemblerowe regeneracji zmeczenia jednostek pieszych (FootRecovery).

Uruchomienie wypisuje oryginalne bajty, szablon kodu i miejsce wywolania dla wersji DOS; wynik jest
wklejony do clash_patcher/exe/profiles/dos_pl.py (_FOOT_RECOVERY_CODE / _FOOT_RECOVERY_CALL).
W szablonie `NN` to odejmowana na mapie liczba (2 * kroki), a `ZZ` liczba ujemna dodawana w zamku
(-5 * kroki, bajt ze znakiem); FootRecovery wstawia je przy zapisie. Wynik jest porownany z bajtami
zapisanymi nizej.
Z argumentem (sciezka do CLASH.EXE) sprawdza dodatkowo oryginalne bajty i brak wpisow relokacji
w obu zmienianych zakresach.
Wymaga: pip install keystone-engine
"""
import os
import sys

from keystone import KS_ARCH_X86, KS_MODE_32, Ks

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from clash_patcher.exe.lefixups import LeFixups  # noqa: E402

ks = Ks(KS_ARCH_X86, KS_MODE_32)

# Plik wersji DOS: offset w pliku = adres w pamieci + 0x39400.
CODE_DELTA = 0x39400

# Typy jednostek pieszych: dzwiek ruchu w tabeli typow gry to kroki (krok, krokh, krokb).
FOOT_TYPES = (0, 1, 2, 3, 4, 9, 10, 11, 15, 16, 17, 20, 21, 23, 24, 25)
MASK = sum(1 << t for t in FOOT_TYPES)

# SubUnit_PredRested (0x27364, 70 bajtow): czy jednostka odpoczela. Nowy kod miesci sie w tych 70 bajtach.
PRED = 0x27364
CODE_LEN = 70
# Building_RestTroops: wywolanie SubUnit_AddTiredness(unit, -50, ...) przekierowane na wejscie "zamek" w nowym kodzie.
REST_CALL = 0x36761
SUB_UNIT_ADD_TIREDNESS = 0x2881D

CODE_ORIG = ("6828000000e880c30c0053515256575589e581ec0c0000008945fc8b45fcf6400d027509c745f801000000"
             "eb07c745f8000000008b45f88945f48b45f489ec5d5f5e5a595bc3")
CALL_ORIG = "e8b720ffff"

# Oczekiwany wynik.
CODE_OFFSET, CALL_OFFSET = PRED + CODE_DELTA, REST_CALL + CODE_DELTA
CODE_TEMPLATE = ("f6400d027511e824000000730d80680aNN7904c6400a0031c0c3b801000000c3e80a0000007303"
                 "6aZZ5ae98a14000051520fb70883f91f7308ba1f8eb3030fa3ca5a59c39090")
CALL_NEW = "e81e0cffff"


def code(steps):
    """70 bajtow kodu dla danej liczby krokow (0.1 mnoznika)."""
    turn, castle = 2 * steps, 5 * steps
    src = f"""
    test byte ptr [eax+0xd], 2
    jne zero
    call isfoot
    jae one
    sub byte ptr [eax+0xa], {turn}
    jns zero
    mov byte ptr [eax+0xa], 0
zero:
    xor eax, eax
    ret
one:
    mov eax, 1
    ret
castle:
    call isfoot
    jae go
    push {-castle}
    pop edx
go:
    jmp {SUB_UNIT_ADD_TIREDNESS:#x}
isfoot:
    push ecx
    push edx
    movzx ecx, word ptr [eax]
    cmp ecx, 0x1f
    jae no
    mov edx, {MASK:#x}
    bt edx, ecx
no:
    pop edx
    pop ecx
    ret
"""
    blob, _ = ks.asm(src, PRED)
    return bytes(blob).ljust(CODE_LEN, b"\x90")


def build():
    """(oryginalne bajty kodu, szablon z NN i ZZ, oryginalne bajty wywolania, nowe bajty wywolania) jako hex."""
    a, b = code(5), code(3)
    assert len(a) == CODE_LEN, len(a)
    # Bajty zalezne od liczby krokow to dokladnie NN i ZZ.
    diff = [i for i in range(CODE_LEN) if a[i] != b[i]]
    assert len(diff) == 2, diff
    nn, zz = diff
    assert (a[nn], b[nn]) == (10, 6) and (a[zz], b[zz]) == (0xE7, 0xF1), (a[nn], a[zz])
    template = bytearray(a.hex().encode())
    template[2 * zz:2 * zz + 2] = b"ZZ"
    template[2 * nn:2 * nn + 2] = b"NN"
    template = template.decode()
    assert template == CODE_TEMPLATE, "szablon rozni sie od zapisanych bajtow"
    assert code(0)[nn] == 0 and code(10)[nn] == 20
    castle_entry = PRED + 0x20            # `call isfoot` w wejsciu "zamek" (0x60784 w pliku)
    new_call = bytes(ks.asm(f"call {castle_entry:#x}", REST_CALL)[0]).hex()
    assert new_call == CALL_NEW, new_call
    return CODE_ORIG, template, CALL_ORIG, new_call


def check_file(path):
    """Sprawdza na prawdziwym pliku gry oryginalne bajty i brak wpisow relokacji w obu zakresach."""
    data = open(path, "rb").read()
    fix = LeFixups(data)
    for off, orig in ((CODE_OFFSET, CODE_ORIG), (CALL_OFFSET, CALL_ORIG)):
        n = len(orig) // 2
        assert data[off:off + n] == bytes.fromhex(orig), f"inne bajty pod 0x{off:X}"
        assert fix.sources_in(data, off, off + n) == [], f"wpis relokacji w 0x{off:X}"
        assert fix.error is None, fix.error
    print(f"{path}: bajty zgodne, brak wpisow relokacji w obu zakresach")


if __name__ == "__main__":
    orig, template, call_orig, call_new = build()
    print(f"maska typow {MASK:#x}: {FOOT_TYPES}")
    print(f"kod   0x{CODE_OFFSET:X}: ({CODE_OFFSET:#x}, {orig!r}, {template!r})")
    print(f"wywolanie 0x{CALL_OFFSET:X}: ({CALL_OFFSET:#x}, {call_orig!r}, {call_new!r})")
    for path in sys.argv[1:]:
        check_file(path)
