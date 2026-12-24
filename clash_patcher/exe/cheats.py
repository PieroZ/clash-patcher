"""Kody (cheaty) wbudowane w gre."""


# znaki, ktore gra potrafi odczytac z klawiatury podczas wpisywania kodu
CHEAT_CHARS = set("qwertyuiopasdfghjkl;'zxcvbnm,.1234567890-= ")


class CheatTable:
    """Kody - tekst XOR 0x32, kazdy w stalym miejscu o stalej maks. dlugosci."""
    kind = "cheats"
    XOR = 0x32

    def __init__(self, key, title, entries, note=""):
        self.key, self.title, self.note = key, title, note
        self.entries = entries     # lista (offset, maks_dlugosc, opis)

    def check(self, data):
        for off, ln, _ in self.entries:
            raw = bytes(data[off:off + ln + 1])
            if raw[-1] != 0:
                return f"0x{off:X}: brak zera kończącego kod"
            txt = bytes(c ^ self.XOR for c in raw[:-1]).rstrip(b"\x32")
            if not all(chr(c) in CHEAT_CHARS for c in txt):
                return f"0x{off:X}: nie wygląda na zakodowany kod"
        return None

    def read(self, data):
        out = []
        for off, ln, _ in self.entries:
            raw = bytes(data[off:off + ln])
            raw = raw.split(b"\x00", 1)[0]
            out.append(bytes(c ^ self.XOR for c in raw).decode("latin-1"))
        return out

    def write(self, data, codes):
        for (off, ln, _), code in zip(self.entries, codes):
            code = code.lower()[:ln]
            enc = bytes(ord(c) ^ self.XOR for c in code)
            data[off:off + ln + 1] = enc + b"\x00" * (ln + 1 - len(enc))


CHEAT_INFO = [
    "Zamienia jednostki zaznaczonego oddziału w armaty",
    "Odkrywa całą mapę",
    "Ustawia bity statusu jednostek oddziału (prawdopodobnie doświadczenie)",
    "Zamienia jednostki zaznaczonego oddziału w pegazy",
    "Pokazuje zdjęcie autorów (team1.gfx)",
    "Ustawia jednej ze statystyk jednostek oddziału 100 (prawdopodobnie HP lub energia)",
    "Pułapka: komunikat „hehe, no bonus” i wyjście z gry",
    "Ustawia graczowi i wszystkim jego zamkom poziom 3",
    "Niszczy oddział lub budynek pod kursorem",
    "Przenosi zaznaczony oddział pod kursor",
    "Wygrywa bieżącą misję",
]


def cheat_entries(start_offsets_lengths):
    return [(off, ln, info) for (off, ln), info in zip(start_offsets_lengths, CHEAT_INFO)]
