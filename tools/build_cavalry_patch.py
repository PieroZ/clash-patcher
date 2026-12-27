"""Zrodlo asemblerowe poprawki "Rycerstwo i Ciezka jazda: zamienione ikonki i postacie" (CodePatch cavalry_look_swap).

Uruchomienie wypisuje (offset, oryginalne bajty, nowe bajty) siedmiu zmian dla wersji DOS; wynik jest
wklejony do clash_patcher/exe/profiles/dos_pl.py (_CAVALRY_SWAP_SITES). Wynik jest porownany z bajtami
zapisanymi nizej, wiec zmiana kodu bez zmiany tabeli konczy sie bledem.
Z argumentem (sciezka do CLASH.EXE) sprawdza dodatkowo oryginalne bajty i to, ze zaden z siedmiu zakresow
nie zawiera wpisu relokacji.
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

# Procedura pomocnicza: numer typu (al) -> numer * 0x58, z zamiana 6 <-> 7 (Ciezka jazda <-> Rycerstwo).
# Lezy w AI_CreateUnitInstance (0x6CFFA), funkcji, ktorej gra nigdy nie wola.
HELPER = 0x6CFFA
HELPER_SRC = """
    movzx eax, al
    lea edx, [eax-6]
    cmp edx, 1
    ja other
    xor eax, 1
other:
    imul eax, eax, 0x58
    ret
"""
HELPER_ORIG = "53515256575589e581ecec0300008945fc8b"

# Szesc funkcji budujacych nazwy plikow grafiki: (adres, miejsce typu na stosie, nazwa).
# W kazdej 8 bajtow `xor eax,eax; mov al,[ebp-N]; imul eax,eax,0x58` zamienia sie na `mov al,[ebp-N]; call HELPER`.
SITES = (
    (0x29A48, 8, "UnitSprite_MapFileName"),
    (0x29AB5, 8, "UnitGfx_PathInfo"),
    (0x29B29, 4, "UnitGfx_PathInfoG"),
    (0x29B9E, 4, "UnitGfx_PathInfoC"),
    (0x29C13, 4, "UnitGfx_PathInfoCPal"),
    (0x29C8E, 8, "UnitGfx_PathAttack"),
)
SITE_ORIG = {8: "31c08a45f86bc058", 4: "31c08a45fc6bc058"}

# Oczekiwany wynik: (offset w pliku, oryginalne bajty, nowe bajty).
EXPECTED = (
    (0xA63FA, "53515256575589e581ecec0300008945fc8b", "0fb6c08d50fa83fa01770383f0016bc058c3"),
    (0x62E48, "31c08a45f86bc058", "8a45f8e8aa350400"),
    (0x62EB5, "31c08a45f86bc058", "8a45f8e83d350400"),
    (0x62F29, "31c08a45fc6bc058", "8a45fce8c9340400"),
    (0x62F9E, "31c08a45fc6bc058", "8a45fce854340400"),
    (0x63013, "31c08a45fc6bc058", "8a45fce8df330400"),
    (0x6308E, "31c08a45f86bc058", "8a45f8e864330400"),
)


def asm(src, addr):
    return bytes(ks.asm(src, addr)[0])


def build():
    """Lista (offset w pliku, oryginalne bajty hex, nowe bajty hex)."""
    helper = asm(HELPER_SRC, HELPER)
    out = [(HELPER + CODE_DELTA, HELPER_ORIG, helper.hex())]
    for addr, slot, _name in SITES:
        new = asm(f"mov al, byte ptr [ebp-{slot}]\ncall {HELPER:#x}", addr)
        assert len(new) == 8, hex(addr)
        out.append((addr + CODE_DELTA, SITE_ORIG[slot], new.hex()))
    assert tuple(out) == EXPECTED, "wynik rozni sie od zapisanych bajtow"
    return out


def check_file(path):
    """Sprawdza na prawdziwym pliku gry oryginalne bajty i brak wpisow relokacji w zmienianych zakresach."""
    data = open(path, "rb").read()
    fix = LeFixups(data)
    for off, orig, _new in EXPECTED:
        n = len(orig) // 2
        assert data[off:off + n] == bytes.fromhex(orig), f"inne bajty pod 0x{off:X}"
        assert fix.sources_in(data, off, off + n) == [], f"wpis relokacji w 0x{off:X}"
        assert fix.error is None, fix.error
    print(f"{path}: bajty zgodne, brak wpisow relokacji w {len(EXPECTED)} zakresach")


if __name__ == "__main__":
    for off, orig, new in build():
        print(f"(0x{off:X}, {orig!r}, {new!r})")
    for path in sys.argv[1:]:
        check_file(path)
