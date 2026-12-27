"""Zrodlo asemblerowe poprawki "Krolowa: ponowna propozycja posla po odmowie" (QueenRetry queen_retry, zakladka "Krolowa").

Uruchomienie wypisuje (offset, oryginalne bajty, szablon) siedmiu zmian dla wersji DOS; NNNNNNNN w szablonie
to liczba tur (dword LE). Wynik jest wklejony do clash_patcher/exe/profiles/dos_pl.py (_QUEEN_RETRY_SITES)
i porownany z bajtami zapisanymi nizej (EXPECTED), wiec zmiana kodu bez zmiany tabeli konczy sie bledem.
Z argumentem (sciezka do CLASH.EXE) sprawdza dodatkowo na pliku: oryginalne bajty siedmiu zmian, wersji
jednobajtowej (N = 1) i progu sily krolestwa; brak wpisow relokacji w zmienianych zakresach; brak wpisow
relokacji celujacych w nie; brak skoku/wolania w sekcji kodu do tych zakresow.
Wymaga: pip install keystone-engine
"""
import os
import struct
import sys

from keystone import KS_ARCH_X86, KS_MODE_32, Ks

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

ks = Ks(KS_ARCH_X86, KS_MODE_32)

# Plik wersji DOS: offset w pliku = adres w pamieci + 0x39400 (sekcja kodu od 0x49400).
CODE_DELTA = 0x39400
CODE_START, CODE_END = 0x49400, 0x49400 + 0xF241A    # rozmiar obiektu kodu z naglowka LE oryginalu

# Kod krolowej (plik 0xA47A4): miejsca, do ktorych skacze nowy kod (offsety w pliku).
FUNC_END = 0xA4E28    # wyjscie z funkcji
MARRIED = 0xA4906     # stan 1..9: potomek, ucieczka, zachcianki
NO_ENVOY = 0xA4901    # 'jmp' do wyjscia: za slaby albo jeszcze nie pora
SET_NEXT = 0xA48C4    # koncowka zgody: bx := tura; ebx += eax; [rekord+0x22885] := bx
SENTINEL = 0x12345678  # liczba tur przy budowaniu, potem zamieniana na MARK
MARK = "NNNNNNNN"


def mem(off):
    return off - CODE_DELTA


# (offset w pliku, oryginalne bajty, instrukcje po kolei; None = tylko bajt ModRM, nizej)
SITES = (
    # wolanie dziennika (w wydanej grze wylaczonego): skok nad nim i trampolina dla stanu 1..9
    (0xA47D3, "50e8394dfcff83c404", [f"jmp {mem(0xA47DC):#x}", f"jmp {mem(MARRIED):#x}"]),
    # test stanu: ecx := stan; -1 -> wyjscie; rozny od 0 -> trampolina; 0 -> dalej
    (0xA47EB, "01d00fbe808328020083f8ff0f842b060000",
     ["add edx, eax", "movsx ecx, byte ptr [edx+0x22883]", "inc ecx",
      f"je {mem(FUNC_END):#x}", f"loop {mem(0xA47D5):#x}"]),
    # drugie wyliczenie adresu rekordu gracza jest zbedne: skok za oba dwordy wpisow relokacji
    (0xA47FD, "8b15", [f"jmp {mem(0xA4809):#x}"]),
    # czy juz pora: tura < [rekord+0x22885] -> bez posla w tej turze
    (0xA4809, "8f05000001d080b883280200000f85ea000000",
     ["mov ecx, dword ptr [eax+0x222f6]", "cmp cx, word ptr [edx+0x22885]",
      f"jb {mem(NO_ENVOY):#x}"]),
    # odmowa: 'mov edx, [swiat]' -> 'mov ebx, [swiat]' (zmienia sie tylko bajt ModRM)
    (0xA48E9, "15", None),
    # ominiecie dworda wpisu relokacji (numer gracza)
    (0xA48EE, "6905", [f"jmp {mem(0xA48F4):#x}"]),
    # eax := N i koncowka zgody bez 'stan := 5': [rekord+0x22885] := tura + N, stan zostaje 0
    (0xA48F4, "8f05000001d0c68083280200ff", [f"mov eax, {SENTINEL:#x}", f"jmp {mem(SET_NEXT):#x}"]),
)

# Oczekiwany wynik: (offset w pliku, oryginalne bajty, szablon nowych bajtow).
EXPECTED = (
    (0xA47D3, "50e8394dfcff83c404", "eb07e92c0100009090"),
    (0xA47EB, "01d00fbe808328020083f8ff0f842b060000", "01c20fbe8a83280200410f842d060000e2d8"),
    (0xA47FD, "8b15", "eb0a"),
    (0xA4809, "8f05000001d080b883280200000f85ea000000", "8b88f6220200663b8a852802000f82e5000000"),
    (0xA48E9, "15", "1d"),
    (0xA48EE, "6905", "eb04"),
    (0xA48F4, "8f05000001d0c68083280200ff", "b8NNNNNNNNebc9909090909090"),
)
# N = 1: jeden bajt (dawny przelacznik z zakladki "Poprawki").
SINGLE = (0xA48FA, "c68083280200ff", "c6808328020000")
# Prog sily krolestwa (QueenStrength) i instrukcje wokol niego.
STRENGTH_CONTEXT = ((0xA481C, "a1f4450700"), (0xA4821, "e88ff6feff"), (0xA4826, "3de8030000"),
                    (0xA482B, "0f8cd0000000"))


def asm(lines, at):
    """Instrukcje po kolei od offsetu `at` w pliku, kazda pod swoim adresem."""
    out = b""
    for line in lines:
        out += bytes(ks.asm(line, mem(at + len(out)))[0])
    return out


def build():
    """Lista (offset w pliku, oryginalne bajty hex, szablon hex z MARK w miejscu liczby tur)."""
    out = []
    for off, orig, lines in SITES:
        n = len(orig) // 2
        if lines is None:                       # bajt ModRM instrukcji spod off - 1
            code = asm(["mov ebx, dword ptr [0x745ec]"], off - 1)
            assert code[0] == 0x8B and code[2:] == bytes.fromhex("ec450700"), code.hex()
            code = code[1:2]
        else:
            code = asm(lines, off)
        assert len(code) <= n, (hex(off), code.hex())
        code += b"\x90" * (n - len(code))       # reszta to nop-y
        out.append((off, orig, code.hex().replace(struct.pack("<I", SENTINEL).hex(), MARK)))
    assert tuple(out) == EXPECTED, "wynik rozni sie od zapisanych bajtow"
    return out


def check_file(path):
    """Na prawdziwym pliku gry: oryginalne bajty, brak wpisow relokacji i skokow w zmienianych zakresach."""
    # Dopiero tu: samo budowanie bajtow wymaga tylko keystone, bez pakietu clash_patcher.
    from clash_patcher.exe.lefixups import LeFixups
    data = open(path, "rb").read()
    fix = LeFixups(data)
    ranges = []
    for off, orig, _new in EXPECTED:
        n = len(orig) // 2
        assert data[off:off + n] == bytes.fromhex(orig), f"inne bajty pod 0x{off:X}"
        assert fix.sources_in(data, off, off + n) == [], f"wpis relokacji w 0x{off:X}"
        ranges.append((off, off + n))
    for off, hx in (SINGLE[:2], *STRENGTH_CONTEXT):
        assert data[off:off + len(hx) // 2] == bytes.fromhex(hx), f"inne bajty pod 0x{off:X}"
    assert fix.error is None, fix.error
    records = 0
    for page in range(1, fix.pages + 1):              # wpisy relokacji celujace w zakresy
        for rec in fix.records(data, page):
            records += 1
            if rec["obj"] == 1 and rec["target"] is not None:
                t = CODE_START + rec["target"]
                assert not any(lo <= t < hi for lo, hi in ranges), f"wpis 0x{rec['at']:X} celuje w 0x{t:X}"
    # kazdy bajt sekcji kodu czytany jako poczatek skoku/wolania (nadzbior prawdziwych instrukcji)
    for a in range(CODE_START, CODE_END - 1):
        b = data[a]
        if b in (0xE8, 0xE9):
            t = a + 5 + struct.unpack_from("<i", data, a + 1)[0]
        elif b == 0x0F and 0x80 <= data[a + 1] <= 0x8F:
            t = a + 6 + struct.unpack_from("<i", data, a + 2)[0]
        elif b == 0xEB or 0x70 <= b <= 0x7F or 0xE0 <= b <= 0xE3:
            t = a + 2 + struct.unpack_from("<b", data, a + 1)[0]
        else:
            continue
        assert not any(lo <= t < hi for lo, hi in ranges), f"0x{a:X} skacze do 0x{t:X}"
    print(f"{path}: bajty zgodne, brak wpisow relokacji i skokow w {len(ranges)} zakresach "
          f"({records} wpisow relokacji)")


if __name__ == "__main__":
    for off, orig, new in build():
        print(f"(0x{off:X}, {orig!r}, {new!r})")
    for path in sys.argv[1:]:
        check_file(path)
