"""Odmiana polskich slow po liczbie.

Zeby w programie nie bylo napisow w stylu "1 tur" albo "3 miejsce".
"""


def lines_word(n):
    if n == 1:
        return "wiersz"
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return "wiersze"
    return "wierszy"


def places_word(n):
    """miejsce / miejsca / miejsc - odmiana po liczbie zmienianych miejsc w pliku."""
    if n == 1:
        return "miejsce"
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return "miejsca"
    return "miejsc"


def turns_word(n):
    """tura / tury / tur - zeby suffiks w polu liczbowym nie brzmial jak '1 tur'."""
    if n == 1:
        return "tura"
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return "tury"
    return "tur"


def places_locative(n):
    """miejsce / miejsca / miejsc - odmiana po liczbie miejsc w kodzie."""
    if n == 1:
        return "miejscu"
    return "miejscach"
