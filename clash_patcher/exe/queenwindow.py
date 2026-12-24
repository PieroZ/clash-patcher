"""Okna z tekstami krolowej: jak gra zlamie wiersze i co sie w nich miesci.

Teksty krolowej rysuja cztery okienka, kazde czcionka 0x11 (gfx\\BUD_INFO.SFN), tak samo jak okienko
daru (patrz giftwindow.py): okno zachcianki (kod 0x9BC7E), okno propozycji malzenstwa (0x9C4BB) i
okno odejscia krolowej (0x9C798) maja tekst miedzy x + 0xAF i x + 0x20D (350 px), okno dworu w zamku
(0xA42E6) miedzy 0xB4 i 0x1F4 (320 px), a wiadomosc o narodzinach potomka idzie do okienka swiatyni
z pergaminem miedzy 0x46 i 0x239 (499 px - dokladnie jak opis daru).

Kazdy z tych tekstow przechodzi przez vsprintf do statycznego bufora 256 B (obiekt danych 2, offset
0x7471C), wiec po sformatowaniu zostaje najwyzej 255 znakow. Wzorcem printf sa wszystkie, dlatego
znak % jest zakazany - z wyjatkiem trzech tekstow odejscia (1-3): te gra formatuje z nazwa zamku
(pole 11 B rekordu budynku, czyli najwyzej 10 znakow), wiec moga zawierac jedno %s.
"""
from typing import NamedTuple

from clash_patcher.exe.giftwindow import (GIFT_NO_GLYPH_WIDTH, gift_glyph_width, gift_wrap)
from clash_patcher.exe.mazovia import mazovia_decode, mazovia_encode


QUEEN_TEXT_MAX = 255            # bajtow po sformatowaniu: bufor vsprintf (obj2 0x7471C) ma 256 B
QUEEN_CASTLE_NAME_MAX = 10      # nazwa zamku: pole 11 B rekordu budynku
QUEEN_NAME_PLACEHOLDER = b"M" * QUEEN_CASTLE_NAME_MAX   # do liczenia szerokosci wierszy


class QueenTextWindow(NamedTuple):
    where: str          # gdzie gra pokazuje tekst (po polsku, do komunikatow)
    width: int          # px
    clean_lines: int    # tyle ma najdluzszy tekst oryginalu
    castle_name: tuple  # numery wpisow grupy, ktore gra formatuje z nazwa zamku (%s)


QUEEN_TEXT_WINDOWS = {
    "marriage": QueenTextWindow("okno propozycji małżeństwa", 350, 4, ()),
    "mood":     QueenTextWindow("okno dworu w zamku", 320, 5, ()),
    "flee":     QueenTextWindow("okno odejścia królowej", 350, 5, (1, 2, 3)),
    "whim":     QueenTextWindow("okno zachcianki", 350, 4, ()),
    "heir":     QueenTextWindow("okno wiadomości o narodzinach", 499, 4, ()),
}


def queen_wrap(raw, group):
    """(wiersze, gubi_znaki) tekstu krolowej z danej grupy: zawijanie jak w grze, w oknie tej grupy,
    z nazwa zamku (%s) policzona jako 10 szerokich liter."""
    raw = bytes(raw).replace(b"%s", QUEEN_NAME_PLACEHOLDER)
    return gift_wrap(raw, width=QUEEN_TEXT_WINDOWS[group].width)


def queen_text_problems(text, group, index):
    """(bledy, ostrzezenia) tekstu krolowej: grupa `group`, wpis `index` (od 0). Blad = pliku nie
    wolno zapisac."""
    win = QUEEN_TEXT_WINDOWS[group]
    raw, bad = mazovia_encode(text)
    errors, warnings = [], []
    if bad:
        errors.append("Znaki, których gra nie ma w swojej stronie kodowej: "
                      + " ".join(bad) + ".")
    has_name = index in win.castle_name
    if has_name:
        if raw.count(b"%") != raw.count(b"%s") or raw.count(b"%s") > 1:
            errors.append("Ten tekst może zawierać najwyżej jedno %s (gra wstawia tam nazwę "
                          "zamku) i żadnego innego znaku %.")
    elif b"%" in raw:
        errors.append("Znak % jest zakazany: gra podaje ten tekst jako wzorzec do printf, "
                      "więc % zostałby potraktowany jak polecenie formatowania i okienko "
                      "pokazałoby przypadkową liczbę albo gra by się wysypała.")
    no_glyph = sorted({b for b in raw
                       if gift_glyph_width(b) == GIFT_NO_GLYPH_WIDTH and b != 0x0A})
    if no_glyph:
        errors.append("Znaki, których nie ma w czcionce okienka (gra nie narysuje ich, "
                      "a w dodatku złamie na nich wiersz): "
                      + " ".join(mazovia_decode(bytes([b])) for b in no_glyph) + ".")
    formatted = len(raw) + (QUEEN_CASTLE_NAME_MAX - 2 if b"%s" in raw else 0)
    if formatted > QUEEN_TEXT_MAX:
        errors.append(f"Tekst ma po sformatowaniu {formatted} bajtów, a gra ma na niego bufor "
                      f"na {QUEEN_TEXT_MAX} (+ bajt zerowy). Dłuższy tekst nadpisałby sąsiednie "
                      "dane gry.")
    lines, lost = queen_wrap(raw, group)
    if not raw.strip():
        if group == "flee":
            warnings.append("Tekst jest pusty, więc gra nie pokaże wtedy okna.")
        else:
            warnings.append(f"Tekst jest pusty, więc {win.where} będzie puste.")
    if lost:
        warnings.append("Jedno ze słów nie mieści się w wierszu. Gra nie dzieli słów: "
                        "wypisuje pusty wiersz i gubi po jednym znaku, aż słowo się zmieści.")
    if len(lines) > win.clean_lines:
        warnings.append(f"Tekst zajmie {len(lines)} wierszy, a bez kłopotu mieszczą się "
                        f"{win.clean_lines} (tyle ma najdłuższy tekst oryginału) - "
                        f"może wyjść poza {win.where}.")
    return errors, warnings
