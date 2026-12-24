"""Nazwy i numery z gry: jednostki, dary swiatyn, artefakty.

Same dane i etykiety do pokazania czlowiekowi - nic tu nie czyta pliku .exe.
"""


UNIT_NAMES = [
    "Pospolite ruszenie", "Lekka piechota", "Ciężka piechota", "Pikinier", "Halabardnik",
    "Lekka jazda", "Ciężka jazda", "Rycerstwo", "Dragon", "Łucznik",
    "Kusznik", "Muszkieter", "Katapulta", "Taran", "Armata",
    "Leśnik", "Góral", "Budowniczy", "Czerw", "Słoń",
    "Cyklop", "Troll", "Skorpion", "Szkielet", "Mag",
    "Duch", "Orzeł", "Pegaz", "Skrzydlak", "Ważka",
    "Smok",
]
UNIT_COUNT = len(UNIT_NAMES)          # 0x00..0x1E - jednostki bojowe


def unit_label(uid):
    if 0 <= uid < UNIT_COUNT:
        return f"{uid:02X}: {UNIT_NAMES[uid]}"
    return f"{uid:02X}: ?"


# Numer daru = przypadek instrukcji wyboru w kodzie wykonujacym dar (0x950DB), 0..15.
# Opis liczy sie z aktualnych wartosci w kodzie, bo one sa edytowalne.
def _knives(n):
    if n == 1:
        return "1 nożyk"
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return f"{n} nożyki"
    return f"{n} nożyków"


def _signed(n):
    return f"{n:+d}"


GIFT_EFFECTS = {
    0:  ("nowy oddział", lambda a: f"{a['troops_min']}–{a['troops_max']} losowych jednostek "
                                   f"dołącza jako nowa armia"),
    1:  ("grom z jasnego nieba", lambda a: "armia ginie"),
    2:  ("usunięcie zmęczenia", lambda a: f"zmęczenie {_signed(a['tired2'])}"),
    3:  ("wzrost morale (dar fabularny)", lambda a: f"morale {_signed(a['morale3'])}"),
    4:  ("uzdrowienie", lambda a: f"zdrowie := {a['health4']}"),
    5:  ("uzdrowienie i wypoczynek", lambda a: f"zdrowie := {a['health5']}, zmęczenie := {a['tired5']}"),
    6:  ("doświadczenie (więcej)", lambda a: _knives(a['exp6'])),
    7:  ("wzrost morale", lambda a: f"morale {_signed(a['morale7'])}"),
    8:  ("doświadczenie (mniej)", lambda a: _knives(a['exp8'])),
    9:  ("złoto", lambda a: f"{a['gold9']} szt. złota"),
    10: ("złoto", lambda a: f"{a['gold10']} szt. złota"),
    11: ("złoto", lambda a: f"{a['gold11']} szt. złota"),
    12: ("złoto", lambda a: f"{a['gold12']} szt. złota"),
    13: ("spadek morale", lambda a: f"morale {_signed(a['morale13'])}"),
    14: ("klątwa", lambda a: f"morale {_signed(a['morale14'])}, zmęczenie {_signed(a['tired14'])}"),
    15: ("brak efektu", lambda a: "nic się nie dzieje"),
}
GIFT_COUNT = len(GIFT_EFFECTS)

# Dary, ktore gra przyjmuje w misjach 2, 6, 12 i 16 dla gracza: kod wejscia do swiatyni (0x95535) losuje tam
# w petli, dopoki nie trafi na dar 0 albo 15. Tabela gracza bez takiego osiagalnego wpisu
# zawiesilaby gre w tych misjach.
GIFT_REROLL_OK = (0, 15)


def gift_label(gid, amounts=None):
    name, describe = GIFT_EFFECTS.get(gid, ("?", lambda a: ""))
    if amounts:
        try:
            desc = describe(amounts)
        except KeyError:
            desc = ""
    else:
        desc = ""
    return f"{gid:02d}: {name}" + (f" ({desc})" if desc else "")


# Obrazek z temple.s32 (jednoczesnie numer dzwieku sfx\artefakt\N.wav, przy -1 gra bierze 7).
# Pominiete 22 i 23: nie maja dzwieku, a 23 to tlo okna daru (wysokosc tla okna daru).
ARTEFACT_NAMES = {
    -1: "(bez obrazka, czyli szczera modlitwa)",
    0: "(grom z jasnego nieba / gniew bogów)",
    1: "(nowy oddział)",
    2: "pierścień zawinięty w chustę",
    3: "medalion Tureoka",
    4: "kielich ze świętym nektarem",
    5: "RĘKAWICA SIŁY",
    6: "MIECZ PALLADYNÓW",
    7: "KSIĘGA WYZNAŃ",
    8: "HEŁM ZDOBYWCÓW",
    9: "ZŁOTY TOPÓR",
    10: "TARCZA TREGÓW / ORĘŻ TREGÓW",
    11: "CUDOWNE CIŻEMKI",
    12: "KLEPSYDRA",
    13: "mieszek diamentów",
    14: "diament",
    15: "szkatuła z kosztownościami / mieszek monet",
    16: "szkatuła / zbutwiała skrzynia",
    17: "szczątki pradawnego władcy",
    18: "okuta tarcza z czaszką (w oryginale nieużywana)",
    19: "CZARNY DIAMENT",
    20: "MIECZ GŁUPCÓW",
    21: "KSIĘGA PLAG",
    24: "magiczny diament Dahar'khu / Xye",
}


def artefact_label(sid):
    return f"{sid:>2}: {ARTEFACT_NAMES.get(sid, '?')}"
