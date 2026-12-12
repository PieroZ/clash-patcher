"""Clash, wersja DOS (CLASH.EXE, polska): adresy znalezisk.

Poza samymi adresami sa tu bajty poprawki zmeczenia i uklad tekstow darow,
bo jedno i drugie dotyczy tylko tej wersji gry.
"""
from clash_patcher.exe.cheats import CheatTable, cheat_entries
from clash_patcher.exe.codepatch import CodePatch, EntrenchBonus
from clash_patcher.exe.fields import (
    CostWithMinimum, Instr, Instr32, TechTable, UnitByteSet, UnitDwordList)
from clash_patcher.exe.gifts import GiftAmount, GiftAmounts, GiftTable, GiftTexts
from clash_patcher.exe.walls import WallTable
from clash_patcher.manual import (
    DESC_NO_GROUND_ON_FLY, DESC_TIREDNESS_ADD, HOW_TIREDNESS_ADD, NOTE_SPLIT_ICON,
    NOTE_TEMPLE_MISSION, TITLE_TEMPLE_MISSION, TITLE_TIREDNESS_ADD, details_codepatch,
    details_cost_min, details_gift_amounts, details_temple, details_temple_mission,
    details_walls)


# Bajty poprawki dla obu miejsc kodu dodajacych zmeczenie. Zmieniany fragment ma 46 bajtow
# i w obu miejscach jest taki sam; rozni go tylko bajt operandu ze slotem ramki, w ktorym
# funkcja trzyma wskaznik na jednostke, wiec {s} w zapisie hex nizej to wlasnie ten bajt.
# Skoki sa wzgledne i nie wychodza poza fragment, a dane adresowane przez ebp, wiec poza tym
# jednym bajtem kod nie zalezy od offsetu w pliku i jedno zrodlo wystarczy na oba miejsca.
# Listing obu wersji kodu z komentarzami jest w HOW_TIREDNESS_ADD.
_TIREDNESS_SITES = {
    0x61C7A: 0x0C,   # SubUnit_AddTiredness (kod 0x2881D, plik 0x61C1D): wskaznik w [ebp-0x0C]
    0x61D5A: 0x14,   # Unit_AddTiredness    (kod 0x288AF, plik 0x61CAF): wskaznik w [ebp-0x14]
}
_TIREDNESS_FRAGMENT = 46   # dlugosc fragmentu; nowy kod jest krotszy, reszta to nop-y

# Oryginal: dodanie w bajcie ze znakiem (tu przekreca sie bajt), przyciecie dopiero po zapisie.
_TIREDNESS_ORIG = (
    "8a45f8 8b55{s} 00420a"           # mov al,[ebp-8]; mov edx,[ebp-slot]; add [edx+0x0A],al
    " 8b55{s} 0fbe520a 85d2 7d07"     # mov edx,[ebp-slot]; movsx edx,[edx+0x0A]; test; jge +7
    " 8b45{s} c6400a00"               # mov eax,[ebp-slot]; mov [eax+0x0A],0     (ponizej zera)
    " 8b45{s} 0fbe400a 83f864 7e07"   # mov eax,[ebp-slot]; movsx eax,..; cmp eax,100; jle +7
    " 8b45{s} c6400a64"               # mov eax,[ebp-slot]; mov [eax+0x0A],100   (powyzej 100)
)

# Poprawka: suma liczona w 32 bitach, przyciecie przed zapisem bajtu. Zrodlo asemblerowe
# (keystone, KS_ARCH_X86 / KS_MODE_32; {slot} to 0x0C albo 0x14):
#      mov   eax, dword ptr [ebp - 8]       ; delta calym dwordem - tak czyta ja sam kod gry
#      mov   edx, dword ptr [ebp - {slot}]
#      movsx edx, byte ptr [edx + 0xa]      ; zmeczenie 0..100
#      add   eax, edx                       ; suma bez przekrecania bajtu
#      test  eax, eax
#      jge   HI
#      xor   eax, eax                       ; ponizej zera -> 0
# HI:  cmp   eax, 0x64
#      jle   PUT
#      mov   al, 0x64                       ; powyzej 100 -> 100
# PUT: mov   edx, dword ptr [ebp - {slot}]
#      mov   byte ptr [edx + 0xa], al       ; dopiero teraz zapis
_TIREDNESS_NEW = (
    "8b45f8 8b55{s} 0fbe520a 01d0"    # mov eax,[ebp-8]; mov edx,[ebp-slot]; movsx; add eax,edx
    " 85c0 7d02 31c0"                 # test eax,eax; jge +2; xor eax,eax
    " 83f864 7e02 b064"               # cmp eax,100; jle +2; mov al,100
    " 8b55{s} 88420a"                 # mov edx,[ebp-slot]; mov [edx+0x0A],al
)


def _tiredness_code(pattern, slot, pad=False):
    """Bajty fragmentu dla podanego slotu ramki; krotszy kod jest dopelniony nop-ami."""
    code = bytes.fromhex(pattern.format(s=f"{-slot & 0xFF:02x}"))
    assert len(code) <= _TIREDNESS_FRAGMENT, len(code)
    assert pad or len(code) == _TIREDNESS_FRAGMENT, len(code)
    return (code + b"\x90" * (_TIREDNESS_FRAGMENT - len(code))).hex()


def _tiredness_sites():
    """Lista (offset, oryginalne bajty, nowe bajty) dla CodePatch "tiredness_add"."""
    return [(off, _tiredness_code(_TIREDNESS_ORIG, slot),
             _tiredness_code(_TIREDNESS_NEW, slot, pad=True))
            for off, slot in _TIREDNESS_SITES.items()]


# Teksty darow leza w pliku pod "wskaznik + DOS_TEXT_DELTA" (loader DOS/4GW dolicza baze).
DOS_TEXT_DELTA = 0x13C400

# Caly obszar tekstow czterech tabel darow: od pierwszego bajtu tekstu pierwszego wpisu tabeli
# swiatyni gracza (0x142C7A, wskaznik 0x687A) do bajtu za ostatnim tekstem tabeli miejsca kultu
# komputera (0x146606, wskaznik 0xA206) - 14 732 bajty wypelnione co do jednego.
DOS_GIFT_POOL = (0x142C7A, 0x146606)


# Cztery porownania pola 0x222F1 w kodzie tworzacym nowy oddzial (0x94AFF) - offsety w pliku wersji DOS (odczytane
# z CLASH.EXE). W wersji Windows nie byly sprawdzane, wiec tam ta sekcja sie nie pokazuje.
TEMPLE_MISSION_CMP_DOS = ((0x94BD4, 2), (0x94BE4, 6), (0x94BF4, 12), (0x94C04, 16))


def _dos_gift_tables():
    return [
        GiftTable("gifts_christian_human", "Świątynia (gracz)", 0x16203C, DOS_TEXT_DELTA, True),
        GiftTable("gifts_christian_ai", "Świątynia (komputer)", 0x16233C, DOS_TEXT_DELTA, False),
        GiftTable("gifts_pagan_human", "Miejsce kultu (gracz)", 0x1621D4, DOS_TEXT_DELTA, True),
        GiftTable("gifts_pagan_ai", "Miejsce kultu (komputer)", 0x1624A4, DOS_TEXT_DELTA, False),
    ]


_DOS_GIFT_TABLES = _dos_gift_tables()


def _dos_gift_amounts():
    """Liczby darow wpisane w kod wersji DOS (offsety w pliku; kod = adres w pamieci + 0x39400)."""
    return GiftAmounts("gift_amounts", "Siła darów świątyń i miejsc kultu", [
        # Kod tworzacy nowy oddzial 0x94AFF: losowanie 1-5 -> mov edx,5 / mov eax,1
        GiftAmount("troops_max", 0, "najwięcej jednostek", Instr32(0x94B1E, "BA"), 1, 10),
        GiftAmount("troops_min", 0, "najmniej jednostek", Instr32(0x94B23, "B8"), 1, 10),
        # Kod wykonujacy dar 0x950DB, kolejne przypadki instrukcji wyboru
        GiftAmount("tired2", 2, "zmęczenie", Instr32(0x95161, "BA"), -100, 100,
                   note="Wartość dodawana, wynik przycięty do 0–100."),
        GiftAmount("morale3", 3, "morale", Instr32(0x951A8, "BA"), -20, 20,
                   note="Wartość dodawana, wynik przycięty do 0–20."),
        GiftAmount("health4", 4, "zdrowie", Instr(0x95218, "C6400F"), 0, 100,
                   note="Wpisywane wprost w pole zdrowia każdej jednostki (nie dodawane)."),
        GiftAmount("health5", 5, "zdrowie", Instr(0x95289, "C6400F"), 0, 100),
        GiftAmount("tired5", 5, "zmęczenie", Instr(0x95294, "C64010"), 0, 100,
                   note="Wpisywane wprost w pole zmęczenia (nie dodawane)."),
        GiftAmount("exp6", 6, "nożyki", Instr(0x952E6, "837DE0"), 0, 99,
                   note="Liczba obrotów pętli dodającej doświadczenie. 3 nożyki = 1 poziom, "
                        "najwyższy poziom to 3, więc 9 wystarcza na pełne doświadczenie."),
        GiftAmount("morale7", 7, "morale", Instr32(0x95330, "BA"), -20, 20),
        GiftAmount("exp8", 8, "nożyki", Instr(0x95381, "837DDC"), 0, 99),
        GiftAmount("gold9", 9, "złoto", Instr32(0x953D4, "B8"), 1, 1000),
        GiftAmount("gold10", 10, "złoto", Instr32(0x953F1, "B8"), 1, 1000),
        GiftAmount("gold11", 11, "złoto", Instr32(0x9542B, "B8"), 1, 1000),
        GiftAmount("gold12", 12, "złoto", Instr32(0x9540E, "B8"), 1, 1000),
        GiftAmount("morale13", 13, "morale", Instr32(0x9543F, "BA"), -20, 20),
        GiftAmount("morale14", 14, "morale", Instr32(0x95486, "BA"), -20, 20),
        GiftAmount("tired14", 14, "zmęczenie", Instr32(0x95498, "BA"), -100, 100),
    ], note="Zakresy są dobrane tak, żeby wartość dało się w grze naprawdę osiągnąć, "
            "bo wyżej gra i tak przycina wynik.",
       details=details_gift_amounts)


DOS_PL = {
    "name": "Clash: wersja DOS (CLASH.EXE, polska)",
    "size": 1481338,
    "features": [
        UnitDwordList("temple", "Świątynia / miejsce kultu", 0x161FFC, 5,
                      Instr(0x94C41, "BA"),
                      note="Losowana jest jedna z aktywnych pozycji (każda z równą szansą).",
                      details=details_temple),
        UnitDwordList("temple_mission", TITLE_TEMPLE_MISSION, 0x162010, 7,
                      Instr(0x94C13, "BA"), note=NOTE_TEMPLE_MISSION,
                      details=details_temple_mission(TEMPLE_MISSION_CMP_DOS)),
        *_DOS_GIFT_TABLES,
        GiftTexts("gift_texts", "Teksty darów świątyń i miejsc kultu", _DOS_GIFT_TABLES,
                  DOS_GIFT_POOL, DOS_TEXT_DELTA),
        _dos_gift_amounts(),
        UnitDwordList("port", "Port", 0x163E0C, 12, Instr(0x9952A, "BA")),
        UnitByteSet("forge", "Wymaga kuźni", 0x161F7C, 12),
        UnitByteSet("workshop", "Wymaga warsztatu", 0x161F88, 12),
        TechTable("tech", "Minimalny poziom zaawansowania", 0x15E7D4),
        WallTable("walls", "Mury: koszt i czas rozbudowy", 0x15FDD8,
                  details=details_walls),
        CostWithMinimum("ap_split", "Dzielenie oddziału / przenoszenie części jednostek",
                        Instr(0x74DAA, "806808"),
                        [Instr(0x74A46, "83F8"), Instr(0x74A9D, "83F8"),
                         Instr(0x751F1, "83F8")],  # kolor krzyzyka na ikonce jednostki (dolny pasek)
                        clamped=False, note=NOTE_SPLIT_ICON,
                        details=details_cost_min),
        CostWithMinimum("ap_join", "Dołączenie całego oddziału do innego",
                        Instr(0x7485D, "BA"), [Instr(0x7484F, "83F8")], clamped=False,
                        note="Tej samej funkcji gra używa przy budowaniu armii na starcie scenariusza, "
                             "dlatego koszt łączenia odejmuje PA także jednostkom startowym.",
                        details=details_cost_min),
        EntrenchBonus("entrench", "Premia do obrony za okopanie", [
            # add dword [ebp-0Ch], N ; jmp short +11h  (zamiast mnozenia x1,25)
            (0x5FE74, "6955F440010000 89D0 C1FA1F C1E208 1BC2 C1F808 8945F4", "8345F4NN EB11"),
            (0x5FF29, "6955F440010000 89D0 C1FA1F C1E208 1BC2 C1F808 8945F4", "8345F4NN EB11"),
        ]),
        CodePatch("no_ground_on_fly", "Naziemne nie dołączają do latających nad niedostępnym terenem", [
            (0x2D54, "1A240F00", "00260F00"),                       # rozmiar obiektu kodu w LE
            (0x74847, "8B45E4E8A5A4FEFF", "E854700C00909090"),      # dolaczanie do oddzialu
            (0x74A92, "8D85FCFCFFFFE857A2FEFF", "E8396E0C00909090909090"),  # przenoszenie do sasiada
            (0x13B820, None,
             "51525356575583EC6089D689DF89C289E0E8EC79F2FFE8000000005D69C6780500006BCF0E01C88B8DC887F2FF"
             "030166837804FF74070FB644241DEB2B0FB7088B85F687F2FF833800740F5189F089FAE8E5A7F3FF5985C075"
             "0E8B850A88F2FF8B0C880FB6440C1E83C4605D5F5E5B5A59C30000000000000000000000000000837DFC0075"
             "1C538B45E80FBF100FBF58028B45E4E867FFFFFF5B85C0750483C8FFC38B45E4E92A34F2FF00000000000053"
             "8D85FCFCFFFF8B55F88B5DFCE83EFFFFFF5B85C0750483C8FFC38D85FCFCFFFFE9FE33F2FF"),
        ], description=DESC_NO_GROUND_ON_FLY, details=details_codepatch(
            'Nowy kod, czyli procedura liczenia kosztu terenu i dwie wstawki wołające ją z miejsc, '
            'w których gra dołącza jednostki do oddziału, leży w wolnym miejscu na końcu '
            'sekcji kodu (<code>0x13B820</code>). Rozmiar sekcji w nagłówku LE '
            '(<code>0x2D54</code>) jest powiększany, żeby DOS/4GW wczytał ją razem z nowym '
            'kodem. Adresy zmiennych gry nowy kod czyta z operandów istniejących instrukcji '
            '(<code>0x2AC03</code>, <code>0x2AC31</code>, <code>0x2AC45</code>), bo DOS/4GW '
            'relokuje dane, a dopisany kod nie ma własnych wpisów relokacji. Źródło '
            'asemblerowe: <code>tools/build_nofly_patch.py</code>.')),
        # bajtowy add + dwa przyciecia -> suma w 32 bitach; bajty: _TIREDNESS_SITES wyzej
        CodePatch("tiredness_add", TITLE_TIREDNESS_ADD, _tiredness_sites(),
                  description=DESC_TIREDNESS_ADD, details=details_codepatch(HOW_TIREDNESS_ADD)),
        CheatTable("cheats", "Kody", cheat_entries([
            (0x14CCE3, 6), (0x14CCEA, 10), (0x14CCF5, 10), (0x14CD00, 7), (0x14CD08, 10),
            (0x14CD13, 12), (0x14CD20, 15), (0x14CD30, 7), (0x14CD38, 8), (0x14CD41, 4), (0x14CD46, 4)])),
    ],
}
