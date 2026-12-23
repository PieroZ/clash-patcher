"""Clash, wersja DOS (CLASH.EXE, polska): adresy znalezisk.

Poza samymi adresami sa tu bajty poprawki zmeczenia i uklad tekstow darow,
bo jedno i drugie dotyczy tylko tej wersji gry.
"""
from clash_patcher.exe.cheats import CheatTable, cheat_entries
from clash_patcher.exe.codepatch import CodePatch, EntrenchBonus
from clash_patcher.exe.fields import (
    CostWithMinimum, Instr, Instr32, TechTable, UnitByteSet, UnitDwordList)
from clash_patcher.exe.gifts import GiftAmount, GiftAmounts, GiftTable, GiftTexts
from clash_patcher.exe.queen import (
    QueenFlight, QueenHeirSex, QueenInterval, QueenRetry, QueenStrength, QueenValue,
    QueenWhimCosts)
from clash_patcher.exe.queen_mood import QueenMood
from clash_patcher.exe.queen_texts import QueenTexts
from clash_patcher.exe.tiredness import FootRecovery, TirednessGain
from clash_patcher.exe.walls import WallTable
from clash_patcher.manual import (
    DESC_CAVALRY_SWAP, DESC_GOD_ANGER_DEATH, DESC_NO_GROUND_ON_FLY, DESC_TIREDNESS_ADD,
    HOW_CAVALRY_SWAP, HOW_GOD_ANGER_DEATH, HOW_TIREDNESS_ADD, NOTE_FOOT_RECOVERY,
    NOTE_QUEEN_FLIGHT, NOTE_QUEEN_HEIR_SEX, NOTE_QUEEN_INTERVAL_AI, NOTE_QUEEN_INTERVAL_WEDDING,
    NOTE_QUEEN_INTERVAL_WHIM, NOTE_QUEEN_MOOD, NOTE_QUEEN_MOOD_HEIR, NOTE_QUEEN_MOOD_WEDDING,
    NOTE_QUEEN_PLAGUE, NOTE_QUEEN_RETRY, NOTE_QUEEN_STRENGTH, NOTE_QUEEN_TEXTS,
    NOTE_QUEEN_WHIM_COSTS, NOTE_SPLIT_ICON, NOTE_TEMPLE_MISSION, NOTE_TIREDNESS_GAIN,
    QUEEN_TEXT_GROUP_TITLES, TITLE_CAVALRY_SWAP, TITLE_FOOT_RECOVERY, TITLE_GOD_ANGER_DEATH,
    TITLE_QUEEN_FLIGHT, TITLE_QUEEN_HEIR_SEX, TITLE_QUEEN_INTERVAL_AI,
    TITLE_QUEEN_INTERVAL_WEDDING, TITLE_QUEEN_INTERVAL_WHIM, TITLE_QUEEN_MOOD,
    TITLE_QUEEN_MOOD_HEIR, TITLE_QUEEN_MOOD_WEDDING, TITLE_QUEEN_PLAGUE, TITLE_QUEEN_RETRY,
    TITLE_QUEEN_STRENGTH, TITLE_QUEEN_TEXTS, TITLE_QUEEN_WHIM_COSTS, TITLE_TEMPLE_MISSION,
    TITLE_TIREDNESS_ADD, TITLE_TIREDNESS_GAIN, details_codepatch, details_cost_min,
    details_foot_recovery, details_gift_amounts, details_queen_flight, details_queen_heir_sex,
    details_queen_interval, details_queen_mood, details_queen_retry, details_queen_strength,
    details_queen_texts, details_queen_value, details_queen_whim_costs, details_temple,
    details_temple_mission, details_tiredness_gain, details_walls)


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


# Bajty poprawki "Gniew Bozy nie zawiesza walki": 98 bajtow pod 0x7B0CA, czyli koniec petli po
# oddzialach w kodzie Gniewu Bozego (funkcja od 0x7AD50). W oryginale lezy tam wolanie animacji
# smierci i powtorzenie dwoch zapisow, ktore ta animacja i tak robi na swoim koncu
# (0x8432B..0x84384): "typ := -1" w rekordzie oddzialu i zwolnienie kafelka pola bitwy. Dlatego
# wchodzi tam dodatkowo sprawdzenie widoku, ktore przed animacja robi kazdy inny wolajacy ja kod.
# Cztery dwordy wpisow relokacji (0x7B0D3, 0x7B0E7, 0x7B101, 0x7B109 - wszystkie na stan bitwy)
# zostaja na swoich miejscach, bo nowy kod nie moze dopisac wlasnego wpisu do tablicy relokacji:
# pierwszy jest operandem instrukcji "add ebx, [bitwa]", trzy pozostale sa omijane skokami.
# Listing obu wersji kodu z komentarzami jest w HOW_GOD_ANGER_DEATH, a zrodlo asemblerowe
# w tools/build_godanger_patch.py (to z niego sa te bajty).
_GOD_ANGER_OFFSET = 0x7B0CA
_GOD_ANGER_ORIG = (
    "8b45f8 e8218e0000"                     # mov eax,[ebp-8]; call 0x83EF3 (animacja smierci)
    " a148bf0700 6b55f81f 01d0"             # eax := &oddzial[i]                 <- wpis relokacji
    " 66c78054030000ffff"                   # mov word [eax+0x354],0xFFFF  (typ := -1)
    " a148bf0700 6b55f81f 01d0"             # to samo wyliczenie drugi raz       <- wpis relokacji
    " 668b8058030000 25ffff0000 6bd828"     # ebx := x * 0x28
    " a148bf0700 01c3"                      # ebx += bitwa                       <- wpis relokacji
    " 8b1548bf0700 6b45f81f 01d0"           # i trzeci raz                       <- wpis relokacji
    " 668b805a030000 25ffff0000 01c0 01d8"  # eax := ebx + y * 2
    " 66c780fe050000ffff"                   # mov word [eax+0x5FE],0xFFFF  (kafelek := wolny)
)
_GOD_ANGER_NEW = (
    "6b5df81f 909090"                       # imul ebx,[ebp-8],0x1F
    " 031d48bf0700"                         # add ebx,[bitwa] -> rekord oddzialu <- wpis relokacji
    " 0fb78358030000 0fb7935a030000"        # movzx eax,[ebx+0x358] (x); movzx edx,[ebx+0x35A] (y)
    " eb04 48bf0700"                        # jmp 0x7B0EB (ominiecie wpisu relokacji)
    " e8dafaffff 85c0"                      # call 0x7ABCA (Battle_IsInView); test eax,eax
    " 7526"                                 # jne 0x7B11A - widac go, od razu animacja
    " eb17"                                 # jmp 0x7B10D (ominiecie dwoch wpisow relokacji)
    " 909090909090909090909048bf07009090909048bf0700"
    " 8b45f8 e8097a0000"                    # mov eax,[ebp-8]; call 0x82B1E (widok na oddzial)
    " e8664c0000"                           # call 0x7FD80 (przerysowanie pola bitwy)
    " 8b45f8 e8d18d0000"                    # mov eax,[ebp-8]; call 0x83EF3 (animacja smierci)
    " 90909090909090909090"                 # do 98 bajtow
)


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


# Zamiana Ciezkiej jazdy (typ 6) i Rycerstwa (typ 7): funkcja pod 0xA63FA zamienia 6 <-> 7 i liczy
# offset rekordu (x 0x58); szesc miejsc wola ja zamiast wlasnego "typ * 0x58" (offset, oryginal, nowe).
_CAVALRY_SWAP_SITES = [
    (0xA63FA, "53515256575589e581ecec0300008945fc8b", "0fb6c08d50fa83fa01770383f0016bc058c3"),
    (0x62E48, "31c08a45f86bc058", "8a45f8e8aa350400"),
    (0x62EB5, "31c08a45f86bc058", "8a45f8e83d350400"),
    (0x62F29, "31c08a45fc6bc058", "8a45fce8c9340400"),
    (0x62F9E, "31c08a45fc6bc058", "8a45fce854340400"),
    (0x63013, "31c08a45fc6bc058", "8a45fce8df330400"),
    (0x6308E, "31c08a45f86bc058", "8a45f8e864330400"),
]

# Miejsca z "mov edx, 10" dodajacym zmeczenie (offset instrukcji, opis); zmienia sie operand.
_TIREDNESS_GAIN_SITES = [
    (0x608C6, "tura skończona z mniej niż 4 PA (tylko gracz)"),
    (0x6B40B, "walka oddziałów: atakujący"),
    (0x6B421, "walka oddziałów: broniący się"),
    (0x6BE22, "atak na zamek lub twierdzę: atakujący"),
]

# Typy jednostek pieszych (bit n w masce 0x03B38E1F w kodzie nowej procedury).
_FOOT_TYPES = (0, 1, 2, 3, 4, 9, 10, 11, 15, 16, 17, 20, 21, 23, 24, 25)

# Odpoczynek jednostek pieszych: oryginalne 70 bajtow pod 0x60764 (NN = 2 x kroki, ZZ = -5 x kroki).
_FOOT_RECOVERY_CODE = (
    0x60764,
    "6828000000e880c30c0053515256575589e581ec0c0000008945fc8b45fcf6400d027509c745f801000000"
    "eb07c745f8000000008b45f88945f48b45f489ec5d5f5e5a595bc3",
    "f6400d02 7511 e824000000 730d 80680aNN 7904 c6400a00 31c0 c3 b801000000 c3 e80a000000"
    " 7303 6aZZ 5a e98a140000 51 52 0fb708 83f91f 7308 ba1f8eb303 0fa3ca 5a 59 c3 9090",
)

# Wolanie przekierowane do wejscia dla zamkow i twierdz w nowej procedurze (0x60784).
_FOOT_RECOVERY_CALL = (0x6FB61, "e8b720ffff", "e81e0cffff")

# Krolowa: kod wolany na poczatku kazdej tury gracza (plik 0xA47A4, adres 0x6B3A4). Graczowi bez
# krolowej (stan 0 pod [rekord+0x22883]) liczy sile krolestwa (funkcja pod 0x93EB5) i porownuje
# ja z progiem - przy co najmniej tylu przychodzi posel. Prog to operand 'cmp eax, 1000'; bajty
# wokol (numer gracza, wolanie funkcji sily, skok 'jl') musza byc takie jak w oryginale.
_QUEEN_STRENGTH = Instr32(0xA4826, "3D")                    # cmp eax, 1000 (wartosc pod 0xA4827)
_QUEEN_STRENGTH_CONTEXT = [(0xA481C, "a1f4450700"), (0xA4821, "e88ff6feff"), (0xA482B, "0f8cd0000000")]

# Posel wraca po odmowie co N tur. Odmowa zostawia stan 0 i wpisuje do [rekord+0x22885] ture
# nastepnej propozycji (tura + N; ta sama koncowka co po zgodzie, 0xA48C4), a na poczatku tury
# gracza bez krolowej gra najpierw sprawdza, czy ta tura juz nadeszla. Miejsce na nowy kod daja
# wylaczone wolanie dziennika (0xA47D3), zbedne drugie wyliczenie adresu rekordu gracza
# (0xA47FD) i krotszy test stanu; dwordy wpisow relokacji zostaja na miejscach (kod je omija).
# NNNNNNNN = N (dword). Zrodlo: tools/build_queen_patch.py, listing w details_queen_retry.
_QUEEN_RETRY_SITES = [
    (0xA47D3, "50e8394dfcff83c404", "eb07 e92c010000 9090"),
    (0xA47EB, "01d00fbe808328020083f8ff0f842b060000", "01c2 0fbe8a83280200 41 0f842d060000 e2d8"),
    (0xA47FD, "8b15", "eb0a"),
    (0xA4809, "8f05000001d080b883280200000f85ea000000", "8b88f6220200 663b8a85280200 0f82e5000000"),
    (0xA48E9, "15", "1d"),
    (0xA48EE, "6905", "eb04"),
    (0xA48F4, "8f05000001d0c68083280200ff", "b8NNNNNNNN ebc9 909090909090"),
]
# N = 1: zamiast nowego kodu jeden bajt (FF -> 00 pod 0xA4900: odmowa zostawia stan 0), czyli dawny
# przelacznik "queen_marriage_retry" z zakladki "Poprawki" - tak zmieniony plik czyta sie jako N = 1.
_QUEEN_RETRY_SINGLE = (0xA48FA, "c68083280200ff", "c6808328020000")

_QUEEN_WHIMS = 0x165414   # 25 x 14 B: u16 koszt + 3 wskazniki tekstu (PL, EN, trzeci)

# Nastroj krolowej (QueenMood). {x} = jeden bajt: h prog potomka, l prog odejscia, f dolna granica
# odmowy (l albo l+1), p / r / a = krok nastroju po zaplaconej zachciance / po odmowie / u komputera.
# Dwordy wpisow relokacji (0xA4D27, 0xA4D2D, 0xA4D5E, 0xA4D64, 0xA4DDC, 0xA4DE2) leza miedzy
# czesciami _a i _b i nowy kod je omija. Zrodlo: tools/build_queen_mood_patch.py.
_QUEEN_MOOD_SITES = {
    "heir":     (0xA491E, {"orig": "83f8{h} 0f85ef000000"}),
    "leave":    (0xA4A2E, {"orig": "83f8{l} 0f8518020000"}),
    "decision": (0xA4CED, {"orig": "85c0 744e", "poor": "85c0 7448"}),
    "pay_a":    (0xA4D17, {"orig": "01d0 0fbe8083280200 83f8{h} 7d18 8b15",
                           "new": "01c2 8a8283280200 04{p} 3c{h} 7e0e eb0a"}),
    "pay_b":    (0xA4D31, {"orig": "8f050000 01d0 fe8083280200",
                           "new": "b0{h} 888283280200 90909090",
                           "poor": "b0{h} 888283280200 85d27402"}),
    "refuse_a": (0xA4D4E, {"orig": "01d0 0fbe8083280200 83f8{f} 7e18 8b15",
                           "new": "01c2 8a8283280200 3c{f} 7e1a 2c{r} eb0a"}),
    "refuse_b": (0xA4D68, {"orig": "8f050000 01d0 fe8883280200",
                           "new": "3c{f} 7d02 b0{f} 888283280200"}),
    "ai_a":     (0xA4DCC, {"orig": "01d0 0fbe8083280200 83f8{h} 7d18 8b15",
                           "new": "01c2 8a8283280200 04{a} 3c{h} 7e0e eb0a"}),
    "ai_b":     (0xA4DE6, {"orig": "8f050000 01d0 fe8083280200",
                           "new": "b0{h} 888283280200 90909090"}),
    "tail":     (0x9BFC4, {"orig": "898534ffffff 8b8534ffffff",
                           "poor": "8b55f0 909090909090909090"}),
}

_QUEEN_TEXT_SEGMENTS = [(0x149047, 0x1491C0), (0x14A5D7, 0x14ACDC), (0x14AD63, 0x14AE7F),
                        (0x14AEAD, 0x14AFED), (0x14B01B, 0x14B191), (0x14B1BF, 0x14B2B1),
                        (0x14B2D1, 0x14CBF5)]
_QUEEN_TEXT_GROUPS = [
    ("marriage", QUEEN_TEXT_GROUP_TITLES["marriage"], [0x164274]),
    ("mood", QUEEN_TEXT_GROUP_TITLES["mood"], [0x165240 + 12 * i for i in range(10)]),
    ("flee", QUEEN_TEXT_GROUP_TITLES["flee"], [0x1653E4 + 12 * i for i in range(4)]),
    ("whim", QUEEN_TEXT_GROUP_TITLES["whim"], [_QUEEN_WHIMS + 2 + 14 * i for i in range(25)]),
    ("heir", QUEEN_TEXT_GROUP_TITLES["heir"], [0x165574, 0x165580]),
]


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
        TirednessGain("tiredness_gain", TITLE_TIREDNESS_GAIN, _TIREDNESS_GAIN_SITES,
                      note=NOTE_TIREDNESS_GAIN, details=details_tiredness_gain),
        FootRecovery("foot_recovery", TITLE_FOOT_RECOVERY, _FOOT_RECOVERY_CODE, _FOOT_RECOVERY_CALL,
                     _FOOT_TYPES, note=NOTE_FOOT_RECOVERY, details=details_foot_recovery),
        QueenStrength("queen_strength", TITLE_QUEEN_STRENGTH, _QUEEN_STRENGTH,
                      _QUEEN_STRENGTH_CONTEXT, note=NOTE_QUEEN_STRENGTH,
                      details=details_queen_strength),
        QueenRetry("queen_retry", TITLE_QUEEN_RETRY, _QUEEN_RETRY_SITES, _QUEEN_RETRY_SINGLE,
                   note=NOTE_QUEEN_RETRY, details=details_queen_retry),
        QueenWhimCosts("queen_whim_costs", TITLE_QUEEN_WHIM_COSTS, _QUEEN_WHIMS,
                       note=NOTE_QUEEN_WHIM_COSTS, details=details_queen_whim_costs),
        QueenInterval("queen_interval_whim", TITLE_QUEEN_INTERVAL_WHIM, Instr32(0xA4D7F, "B8"),
                      Instr32(0xA4D7A, "BA"), [(0xA4D84, "e86d0efcff")], 2,
                      note=NOTE_QUEEN_INTERVAL_WHIM, details=details_queen_interval),
        QueenInterval("queen_interval_wedding", TITLE_QUEEN_INTERVAL_WEDDING, Instr32(0xA48BA, "B8"),
                      Instr32(0xA48B5, "BA"), [(0xA48BF, "e83213fcff")], 1,
                      note=NOTE_QUEEN_INTERVAL_WEDDING, details=details_queen_interval),
        QueenInterval("queen_interval_ai", TITLE_QUEEN_INTERVAL_AI, Instr32(0xA4DFD, "B8"),
                      Instr32(0xA4DF8, "BA"), [(0xA4E02, "e8ef0dfcff")], 1,
                      note=NOTE_QUEEN_INTERVAL_AI, details=details_queen_interval),
        QueenMood("queen_mood", TITLE_QUEEN_MOOD, _QUEEN_MOOD_SITES, note=NOTE_QUEEN_MOOD,
                  details=details_queen_mood),
        QueenValue("queen_mood_wedding", TITLE_QUEEN_MOOD_WEDDING, Instr(0xA48A8, "C68083280200"),
                   [(0xA48A6, "01d0")], 5, 1, 9, note=NOTE_QUEEN_MOOD_WEDDING,
                   details=details_queen_value),
        QueenValue("queen_mood_heir", TITLE_QUEEN_MOOD_HEIR, Instr(0xA498B, "C68083280200"),
                   [(0xA4989, "01d0")], 5, 1, 9, note=NOTE_QUEEN_MOOD_HEIR,
                   details=details_queen_value),
        QueenHeirSex("queen_heir_sex", TITLE_QUEEN_HEIR_SEX, 0xA4941,
                     [(0xA4935, "ba64000000"), (0xA493A, "31c0"), (0xA493C, "e8b512fcff"),
                      (0xA4946, "c645f821")], note=NOTE_QUEEN_HEIR_SEX,
                     details=details_queen_heir_sex),
        QueenFlight("queen_flight", TITLE_QUEEN_FLIGHT, 0xA4C14, (0x5B672, 0x5B6A1, 0x5B71B, 0x5B799),
                    note=NOTE_QUEEN_FLIGHT, details=details_queen_flight),
        QueenValue("queen_plague", TITLE_QUEEN_PLAGUE, Instr(0xA4B58, "80889DC80700"),
                   [(0xA4B51, "80a09dc80700f8")], 5, 1, 7, note=NOTE_QUEEN_PLAGUE,
                   details=details_queen_value),
        QueenTexts("queen_texts", TITLE_QUEEN_TEXTS, _QUEEN_TEXT_GROUPS, _QUEEN_TEXT_SEGMENTS,
                   DOS_TEXT_DELTA, note=NOTE_QUEEN_TEXTS, details=details_queen_texts),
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
        # przewiniecie widoku do ginacego oddzialu, bo inaczej animacja smierci nie ma konca;
        # bajty: _GOD_ANGER_ORIG / _GOD_ANGER_NEW wyzej
        CodePatch("god_anger_death", TITLE_GOD_ANGER_DEATH,
                  [(_GOD_ANGER_OFFSET, _GOD_ANGER_ORIG, _GOD_ANGER_NEW)],
                  description=DESC_GOD_ANGER_DEATH,
                  details=details_codepatch(HOW_GOD_ANGER_DEATH)),
        # Rycerstwo <-> Ciezka jazda: jedna funkcja pod 0xA63FA i szesc wolan; bajty: _CAVALRY_SWAP_SITES wyzej
        CodePatch("cavalry_look_swap", TITLE_CAVALRY_SWAP, _CAVALRY_SWAP_SITES,
                  description=DESC_CAVALRY_SWAP, details=details_codepatch(HOW_CAVALRY_SWAP)),
        CheatTable("cheats", "Kody", cheat_entries([
            (0x14CCE3, 6), (0x14CCEA, 10), (0x14CCF5, 10), (0x14CD00, 7), (0x14CD08, 10),
            (0x14CD13, 12), (0x14CD20, 15), (0x14CD30, 7), (0x14CD38, 8), (0x14CD41, 4), (0x14CD46, 4)])),
    ],
}
