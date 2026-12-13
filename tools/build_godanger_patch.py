"""Zrodlo asemblerowe poprawki "Gniew Bozy nie zawiesza walki" (CodePatch god_anger_death).

Uruchomienie wypisuje bajty dla wersji DOS; wynik jest wklejony do
clash_patcher/exe/profiles/dos_pl.py (_GOD_ANGER_ORIG / _GOD_ANGER_NEW).
Z argumentem (sciezka do CLASH.EXE) sprawdza dodatkowo, czy oryginalne bajty i wpisy
relokacji w pliku zgadzaja sie z tym, co zalozone nizej.
Wymaga: pip install keystone-engine
"""
import struct
import sys

from keystone import KS_ARCH_X86, KS_MODE_32, Ks

ks = Ks(KS_ARCH_X86, KS_MODE_32)

# Plik wersji DOS: offset w pliku = adres w pamieci - 0x10000 + 0x49400 = adres + 0x39400.
CODE_DELTA = 0x39400

# Funkcje gry wolane przez poprawke (adresy w pamieci).
BATTLE_IS_IN_VIEW = 0x417CA      # Battle_IsInView(eax=x, edx=y) -> eax: kafelek w widoku 7x7
BATTLE_CENTER_ON_UNIT = 0x4971E  # Battle_CenterOnUnit(eax=idx): widok = jednostka-3, z przyciecem
BATTLE_DRAW_FIELD = 0x46980      # Battle_DrawField(): przerysowanie widoku 7x7
DEATH_ANIM = 0x4AAF3             # DeathAnim(eax=idx): animacja smierci, zwolnienie slotu

# Zmieniany fragment: koniec petli po 22 oddzialach w GodAnger (0x41950).
# Konczy sie tuz przed `jmp 0x41C4B` (powrot na poczatek petli), ktore zostaje nietkniete,
# bo celuja w nie dwa skoki z poczatku petli.
START, END = 0x41CCA, 0x41D2C

# Wpisy relokacji (typ 7, obiekt 2, offset 0x7BF48 = g_Battle) lezace w tym fragmencie.
# Loader DOS/4GW dolicza do tych czterech bajtow baze obiektu danych, wiec nowy kod nie moze
# ich ani przesunac, ani zmienic: dopisanie wlasnego wpisu wymagaloby przebudowania calej
# tablicy relokacji, a to przesunelo by wszystko dalej w pliku.
RELOCS = (0x41CD3, 0x41CE7, 0x41D01, 0x41D09)
G_BATTLE = 0x7BF48

# Oryginalne bajty fragmentu (CLASH.EXE, wersja DOS, 1 481 338 B).
ORIG_HEX = (
    "8b45f8 e8218e0000"                   # mov eax,[ebp-8]; call DeathAnim
    "a1 48bf0700 6b55f81f 01d0"           # mov eax,[g_Battle]; imul edx,[ebp-8],0x1f; add eax,edx
    "66c78054030000ffff"                  # mov word [eax+0x354],0xFFFF      (typ := -1)
    "a1 48bf0700 6b55f81f 01d0"           # to samo wyliczenie wskaznika drugi raz
    "668b8058030000 25ffff0000 6bd828"    # ax := [eax+0x358] (x); eax &= 0xFFFF; ebx := eax*0x28
    "a1 48bf0700 01c3"                    # ebx += g_Battle
    "8b15 48bf0700 6b45f81f 01d0"         # i trzeci raz
    "668b805a030000 25ffff0000 01c0 01d8"  # ax := [eax+0x35A] (y); eax &= 0xFFFF; eax *= 2; += ebx
    "66c780fe050000ffff"                  # mov word [eax+0x5FE],0xFFFF      (kafelek := wolny)
)


def build():
    """(offset w pliku, oryginalne bajty hex, nowe bajty hex) poprawki."""
    orig = bytes.fromhex(ORIG_HEX)
    assert len(orig) == END - START, len(orig)
    for r in RELOCS:
        o = r - START
        assert struct.unpack_from("<I", orig, o)[0] == G_BATTLE, hex(r)

    blob = bytearray(b"\x90" * len(orig))   # wszystko, czego kod nie zajmie, to nop-y

    def put(at, src):
        """Wstawia instrukcje pod adresem `at`; pilnuje, zeby nie ruszyc wpisow relokacji."""
        code = bytes(ks.asm(src, at)[0])
        for k, b in enumerate(code):
            assert all(not (r <= at + k < r + 4) or b == orig[at + k - START] for r in RELOCS), src
        blob[at - START:at - START + len(code)] = code
        return at + len(code)

    # Przed animacja smierci trzeba przewinac widok do umierajacej jednostki - dokladnie tak,
    # jak robi to kod animacji ataku (AttackAnim, 0x49D4C), jedyny inny wolajacy DeathAnim.
    # [ebp-8] = numer slotu (i), [ebp-4] = numer gracza.
    end = put(START, "imul ebx, dword ptr [ebp-8], 0x1f")       # ebx = i*0x1F
    assert end <= RELOCS[0] - 2, hex(end)        # musi zmiescic sie przed `add ebx, [g_Battle]`
    put(RELOCS[0] - 2, f"add ebx, dword ptr [{G_BATTLE:#x}]")   # ebx = &g_Battle[i], wpis relokacji
    body = RELOCS[0] + 4
    end = put(body, "movzx eax, word ptr [ebx+0x358]")          # x oddzialu
    end = put(end, "movzx edx, word ptr [ebx+0x35a]")           # y oddzialu
    assert end <= RELOCS[1] - 2, hex(end)
    put(RELOCS[1] - 2, f"jmp {RELOCS[1] + 4:#x}")               # ominiecie dworda relokacji

    # Jednostka poza widokiem: przewiniecie widoku i przerysowanie pola bitwy. Lezy za ostatnim
    # dwordem relokacji, bo tylko tam jest na to dosc miejsca pod rzad.
    scroll = RELOCS[3] + 4
    death = put(scroll, "mov eax, dword ptr [ebp-8]")
    death = put(death, f"call {BATTLE_CENTER_ON_UNIT:#x}")       # widok na umierajaca jednostke
    death = put(death, f"call {BATTLE_DRAW_FIELD:#x}")           # i przerysowanie pola bitwy

    end = put(RELOCS[1] + 4, f"call {BATTLE_IS_IN_VIEW:#x}")
    end = put(end, "test eax, eax")
    end = put(end, f"jne {death:#x}")                           # widac ja - od razu smierc
    end = put(end, f"jmp {scroll:#x}")                          # ominiecie dwoch dwordow relokacji
    assert end <= RELOCS[2], hex(end)

    end = put(death, "mov eax, dword ptr [ebp-8]")
    end = put(end, f"call {DEATH_ANIM:#x}")                      # animacja smierci jak w oryginale
    assert end <= END, hex(end)

    for r in RELOCS:                        # dwordy relokacji zostaja co do bajtu
        blob[r - START:r - START + 4] = orig[r - START:r - START + 4]
    # Oba zapisy "typ := -1" i "kafelek := wolny" wypadaja: DeathAnim konczy sie tymi samymi
    # dwoma zapisami (0x4AF2B..0x4AF84), wiec w oryginale sa one tu drugi raz.
    return START + CODE_DELTA, orig.hex(), bytes(blob).hex()


def check_file(path):
    """Sprawdza na prawdziwym pliku gry oryginalne bajty i cztery wpisy relokacji."""
    d = open(path, "rb").read()
    off = START + CODE_DELTA
    assert d[off:off + END - START] == bytes.fromhex(ORIG_HEX), "inne bajty fragmentu"
    le = struct.unpack_from("<I", d, 0x3C)[0]
    u32 = lambda o: struct.unpack_from("<I", d, le + o)[0]
    page = (START - 0x10000) // u32(0x28) + 1           # obiekt 1 zaczyna sie od strony 1
    base = 0x10000 + (page - 1) * u32(0x28)
    p = le + u32(0x6C) + struct.unpack_from("<I", d, le + u32(0x68) + (page - 1) * 4)[0]
    stop = le + u32(0x6C) + struct.unpack_from("<I", d, le + u32(0x68) + page * 4)[0]
    found = []
    while p < stop:                                     # wpisy: typ, flagi, offset w stronie, cel
        src, flags = d[p], d[p + 1]
        srcoff = struct.unpack_from("<h", d, p + 2)[0]
        p += 4 + (1 if src & 0x20 else 0)
        p += 2 if flags & 0x40 else 1
        if src & 0xF != 2:
            p += 4 if flags & 0x10 else 2
        assert not src & 0x20, "lista zrodel - nieobslugiwana tutaj"
        if START <= base + srcoff < END:
            found.append(base + srcoff)
    assert found == list(RELOCS), [hex(a) for a in found]
    print(f"{path}: bajty i {len(found)} wpisy relokacji zgodne")


if __name__ == "__main__":
    off, orig, new = build()
    print(f"offset {off:#x}, dlugosc {len(orig) // 2}")
    print("orig", orig)
    print("new ", new)
    for path in sys.argv[1:]:
        check_file(path)
