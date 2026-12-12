"""Strona kodowa Mazovia: tak gra (wersja DOS) trzyma polskie teksty w pliku."""


# Bajty 0x80-0xFF strony kodowej Mazovia.
MAZOVIA_HIGH = (
    "ÇüéâäàąçêëèïîćÄĄ"   # 0x80
    "ĘęłôöĆûùŚÖÜ¢Ł¥śƒ"   # 0x90
    "ŹŻóÓńŃźż¿⌐¬½¼¡«»"   # 0xA0
    "░▒▓│┤╡╢╖╕╣║╗╝╜╛┐"   # 0xB0
    "└┴┬├─┼╞╟╚╔╩╦╠═╬╧"   # 0xC0
    "╨╤╥╙╘╒╓╫╪┘┌█▄▌▐▀"   # 0xD0
    "αßΓπΣσµτΦΘΩδ∞φε∩"   # 0xE0
    "≡±≥≤⌠⌡÷≈°∙·√ⁿ²■ "   # 0xF0
)


def mazovia_decode(raw):
    """Bajty w kodowaniu Mazovia -> tekst."""
    return "".join(chr(b) if b < 0x80 else MAZOVIA_HIGH[b - 0x80] for b in raw)


def mazovia_text(data, offset, limit=400):
    """Tekst gry (kodowanie Mazovia, zakonczony zerem) spod offsetu w pliku."""
    if not 0 <= offset < len(data):
        return ""
    end = offset
    while end < min(offset + limit, len(data)) and data[end] != 0:
        end += 1
    return mazovia_decode(data[offset:end])


# Odwrotnosc tablicy wyzej. setdefault, bo niektore znaki sa w niej po dwa razy (0xFF to druga
# spacja, 0xFA drugi znak ·) - zapisujemy zawsze ten o nizszym kodzie, czyli ten z oryginalu.
MAZOVIA_ENCODE = {chr(b): b for b in range(0x20, 0x7F)}
for _i, _ch in enumerate(MAZOVIA_HIGH):
    MAZOVIA_ENCODE.setdefault(_ch, 0x80 + _i)
MAZOVIA_ENCODE["\n"] = 0x0A           # w tekstach gry wymusza zlamanie wiersza


def mazovia_encode(text):
    """Tekst -> (bajty w kodowaniu Mazovia, lista znakow, ktorych ta strona kodowa nie ma)."""
    out, bad = bytearray(), []
    for ch in text.replace("\r\n", "\n").replace("\r", "\n"):
        b = MAZOVIA_ENCODE.get(ch)
        if b is None:
            if ch not in bad:
                bad.append(ch)
        else:
            out.append(b)
    return bytes(out), bad
