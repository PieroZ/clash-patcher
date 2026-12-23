"""Okienko daru swiatyni: jak gra zlamie wiersze i co sie jeszcze w nim miesci.

Program pokazuje to na biezaco przy pisaniu opisu daru, zeby tekst nie wyszedl
za pergamin ani na obrazek daru.
"""
from clash_patcher.exe.mazovia import mazovia_decode, mazovia_encode


# Tekst daru rysuje kod okienka daru (0x94DDC): pergamin z temple.s32 (klatka 0x16, 329x178 px,
# od y = 150, i klatka 0x17 obok niej, 311x168 px, od y = 156 - razem y 150..327), obrazek daru
# (kazda klatka 58x39 px) w (294, 285), czyli x 294..351 i y 285..323,
# i tekst czcionka 0x11 (gfx\BUD_INFO.SFN, odstep 1 px za znakiem, wiersz co 20 px) miedzy
# x = 0x46 i x = 0x239, od y = 0xD2, z wyrownaniem 6 - zawijanie po slowach, kazdy wiersz
# wysrodkowany (kod rysujacy tekst, 0x59CC7).
GIFT_TEXT_WIDTH = 0x239 - 0x46        # 499 px - tyle miesci sie w wierszu
GIFT_FONT_SPACING = 1
GIFT_LINES_CLEAN = 4                  # tyle wierszy miesci sie nad obrazkiem daru (jak w oryginale)
GIFT_LINES_MAX = 6                    # tyle jeszcze miesci sie na pergaminie (ostatni y = 310)

# Szerokosci klatek czcionki BUD_INFO.SFN dla znakow 0x20..0xE1, odczytane z pliku gry
# (gfx\BUD_INFO.SFN w DATA\MINIMUM.RES, naglowek klatki znak-0x20: u16 szerokosc, u16 wysokosc).
# Znaki 0xE2..0xFF nie maja w tej czcionce klatki: gra czyta wtedy naglowek spod offsetu 0
# i dostaje szerokosc 0x1000, czyli jeden taki znak od razu przepelnia wiersz.
GIFT_GLYPH_WIDTHS = bytes((
    4,  3,  6,  4,  4,  4, 10,  3,  4,  4,  4,  4,  4,  4,  2,  4,   # 0x20
    8,  5,  7,  7,  7,  7,  8,  7,  7,  8,  4,  4,  4,  4,  4,  5,   # 0x30
    4,  7,  8,  7,  7,  7,  5,  7,  7,  4,  6,  7,  7, 10,  7,  8,   # 0x40
    7,  8,  7,  6,  6,  7,  7, 12,  8,  8,  8,  4,  4,  4,  4,  4,   # 0x50
    4,  7,  8,  7,  8,  7,  5,  7,  7,  2,  3,  7,  2, 12,  7,  8,   # 0x60
    7,  7,  5,  5,  5,  7,  7, 12,  6,  7,  8,  4,  4,  4,  4,  4,   # 0x70
    4,  7,  4,  4,  7,  4,  7,  4,  4,  4,  4,  4,  4,  7,  7,  7,   # 0x80
    7,  7,  6,  4,  8,  7,  4,  4,  6,  8,  7,  4,  7,  4,  5,  4,   # 0x90
    8,  8,  8,  8,  7,  7,  8,  8,  4,  4,  4,  4,  4,  4,  4,  4,   # 0xA0
    4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,   # 0xB0
    4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,   # 0xC0
    4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,  4,   # 0xD0
    4,  7,                                                           # 0xE0
))
GIFT_GLYPH_FIRST, GIFT_GLYPH_LAST = 0x20, 0x20 + len(GIFT_GLYPH_WIDTHS) - 1
GIFT_NO_GLYPH_WIDTH = 0x1000


def gift_glyph_width(b):
    if GIFT_GLYPH_FIRST <= b <= GIFT_GLYPH_LAST:
        return GIFT_GLYPH_WIDTHS[b - GIFT_GLYPH_FIRST]
    return GIFT_NO_GLYPH_WIDTH


def gift_text_width(raw):
    """Szerokosc tekstu w pikselach, tak jak liczy to gra (0x59AD0): znaki nowego wiersza pomijane,
    za kazdym pozostalym jeden piksel odstepu, wynik obcinany do 16 bitow."""
    w = 0
    for b in raw:
        if b != 0x0A:
            w += gift_glyph_width(b) + GIFT_FONT_SPACING
    return w & 0xFFFF


def gift_find_wrap(raw, width=GIFT_TEXT_WIDTH):
    """Zawijanie wiersza, tak jak w grze (0x59B52): indeks znaku nowego wiersza, albo gdy tekst przekroczy
    szerokosc wiersza - indeks ostatniej spacji przed przekroczeniem (0, gdy spacji nie bylo),
    albo -1 na koncu tekstu."""
    acc, last = 0, 0
    for i, b in enumerate(raw):
        if b == 0x0A:
            return i
        if b == 0x20:
            last = i
        acc += gift_glyph_width(b) + GIFT_FONT_SPACING
        if acc > width:
            return last
    return -1


def gift_wrap(raw, width=GIFT_TEXT_WIDTH):
    """Wiersze, na jakie gra podzieli tekst daru, tak jak kod rysujacy tekst (0x59CC7) dla
    wyrownania 6, oraz czy przy tym gubi znaki.

    Zwraca (wiersze, gubi_znaki). Gra nie dzieli slow: gdy w wierszu nie ma ani jednej spacji,
    zawijanie zwraca 0, wiec gra wypisuje pusty wiersz i wyrzuca pierwszy znak reszty
    (`rest = rest[p+1:]`) - i tak az slowo sie zmiesci."""
    lines, rest, lost = [], bytes(raw), False
    while gift_text_width(rest) > width or 0x0A in rest:
        p = gift_find_wrap(rest, width)
        if p < 0:                     # w grze nie moze sie zdarzyc (petla sprawdza to samo)
            break
        if p == 0 and rest[:1] != b"\n":
            lost = True
        lines.append(rest[:p])
        rest = rest[p + 1:]
    lines.append(rest)
    return lines, lost


def gift_text_problems(text, with_sprite=True):
    """(bledy, ostrzezenia) tekstu daru. Blad = pliku nie wolno zapisac."""
    raw, bad = mazovia_encode(text)
    errors, warnings = [], []
    if bad:
        errors.append("Znaki, których gra nie ma w swojej stronie kodowej: "
                      + " ".join(bad) + ".")
    if b"%" in raw:
        errors.append("Znak % jest zakazany: gra podaje tekst daru jako wzorzec do printf, "
                      "więc % zostałby potraktowany jak polecenie formatowania i okienko "
                      "pokazałoby przypadkową liczbę albo gra by się wysypała.")
    no_glyph = sorted({b for b in raw if gift_glyph_width(b) == GIFT_NO_GLYPH_WIDTH and b != 0x0A})
    if no_glyph:
        errors.append("Znaki, których nie ma w czcionce okienka daru (gra nie narysuje ich, "
                      "a w dodatku złamie na nich wiersz): "
                      + " ".join(mazovia_decode(bytes([b])) for b in no_glyph) + ".")
    lines, lost = gift_wrap(raw)
    if not raw.strip():
        warnings.append("Tekst jest pusty, więc gra pokaże okienko z samym obrazkiem.")
    if lost:
        warnings.append("Jedno ze słów nie mieści się w wierszu. Gra nie dzieli słów: "
                        "wypisuje pusty wiersz i gubi po jednym znaku, aż słowo się zmieści.")
    if len(lines) > GIFT_LINES_MAX:
        warnings.append(f"Tekst zajmie {len(lines)} wierszy, a na pergaminie mieści się "
                        f"{GIFT_LINES_MAX}. Wiersze od {GIFT_LINES_MAX + 1}. gra narysuje poniżej "
                        "okienka i zostaną na mapie, dopóki gra jej nie przerysuje.")
    elif len(lines) > GIFT_LINES_CLEAN:
        msg = (f"Tekst zajmie {len(lines)} wierszy, a bez kłopotu mieszczą się "
               f"{GIFT_LINES_CLEAN} (tyle ma najdłuższy tekst oryginału). ")
        msg += ("Dalsze przejdą przez obrazek daru." if with_sprite else
                "Dalsze wejdą w dolny pas okienka, gdzie zwykle jest obrazek daru.")
        if len(lines) == GIFT_LINES_MAX:
            msg += f" {GIFT_LINES_MAX}. wiersz wystaje też poniżej prawej połowy pergaminu."
        warnings.append(msg)
    return errors, warnings
