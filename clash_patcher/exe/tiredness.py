"""Zmeczenie jednostek: jak szybko rosnie i jak szybko jednostki piesze je odsypiaja.

Oba ustawienia to mnozniki 0.0-1.0 co 0.1 (1.0 = oryginal). Gra liczy zmeczenie na liczbach
calkowitych, a kroki oryginalu (+10, -20, -50) dziela sie przez 10, wiec kazdy krok mnoznika
daje dokladna liczbe, bez zaokraglania. Adresy i bajty leza w profilu wersji gry.
"""
from clash_patcher.exe.fields import Instr32

STEPS = 10                  # mnoznik ma 10 krokow po 0.1


def factor_steps(factor):
    """Mnoznik 0.0-1.0 -> liczba krokow 0..10 (wartosci spoza zakresu sa przycinane)."""
    return max(0, min(STEPS, round(factor * STEPS)))


class TirednessGain:
    """Meczenie: ile zmeczenia dochodzi za walke i za ture skonczona prawie bez PA.

    sites: lista (offset instrukcji 'mov edx, 10', opis miejsca). Zmienia sie tylko argument
    instrukcji, we wszystkich miejscach na te sama liczbe 0..10."""
    kind = "tiredness_gain"
    BASE = 10                # tyle dodaje oryginal w kazdym z tych miejsc

    def __init__(self, key, title, sites, note="", details=""):
        self.key, self.title, self.note, self.details = key, title, note, details
        self.sites = [(Instr32(off, "BA"), label) for off, label in sites]

    @classmethod
    def points(cls, factor):
        """Ile zmeczenia gra doda przy tym mnozniku."""
        return cls.BASE * factor_steps(factor) // STEPS

    def check(self, data):
        for ins, _ in self.sites:
            err = ins.check(data)
            if err:
                return err
            if not 0 <= ins.read(data) <= self.BASE:
                return (f"0x{ins.value_offset:X}: wartość {ins.read(data)} "
                        f"spoza zakresu 0–{self.BASE}")
        if len({ins.read(data) for ins, _ in self.sites}) > 1:
            return "miejsca dodające zmęczenie mają różne wartości"
        return None

    def read(self, data):
        return self.sites[0][0].read(data) / self.BASE

    def write(self, data, factor):
        for ins, _ in self.sites:
            ins.write(data, self.points(factor))


class FootRecovery:
    """Regeneracja zmeczenia jednostek pieszych: na mapie i w zamku albo twierdzy.

    code: (offset, oryginalne_bajty_hex, szablon_hex) z 'NN' w miejscu liczby odejmowanej na
    mapie i 'ZZ' w miejscu liczby (ujemnej) dodawanej w zamku; call: (offset, oryginalne_bajty_hex,
    nowe_bajty_hex). Przy mnozniku 1.0 w pliku sa oryginalne bajty."""
    kind = "foot_recovery"
    TURN, CASTLE = 20, 50    # tyle zmeczenia odejmuje oryginal na ture: na mapie / w budynku

    def __init__(self, key, title, code, call, unit_types, note="", details=""):
        self.key, self.title, self.note, self.details = key, title, note, details
        self.code_offset, self.code_orig = code[0], bytes.fromhex(code[1])
        self.template = code[2].replace(" ", "")
        self.call_offset, self.call_orig = call[0], bytes.fromhex(call[1])
        self.call_new = bytes.fromhex(call[2])
        self.unit_types = tuple(unit_types)
        assert len(self.code_orig) == len(self._build(0)), key
        assert len(self.call_orig) == len(self.call_new), key

    @classmethod
    def points(cls, factor):
        """(na mapie, w zamku): ile zmeczenia schodzi jednostce pieszej na ture."""
        n = factor_steps(factor)
        return cls.TURN * n // STEPS, cls.CASTLE * n // STEPS

    def _build(self, steps):
        turn, castle = self.points(steps / STEPS)
        return bytes.fromhex(self.template.replace("NN", f"{turn:02x}")
                             .replace("ZZ", f"{-castle & 0xFF:02x}"))

    def _steps(self, data):
        """Liczba krokow 0..10 odczytana z pliku albo None, gdy bajty nie sa znane."""
        code = bytes(data[self.code_offset:self.code_offset + len(self.code_orig)])
        call = bytes(data[self.call_offset:self.call_offset + len(self.call_orig)])
        if code == self.code_orig and call == self.call_orig:
            return STEPS
        if call == self.call_new:
            for steps in range(STEPS):
                if code == self._build(steps):
                    return steps
        return None

    def check(self, data):
        if self._steps(data) is None:
            return (f"0x{self.code_offset:X}, 0x{self.call_offset:X}: kod odpoczynku nie wygląda "
                    "ani jak oryginał, ani jak znana zmiana")
        return None

    def read(self, data):
        return self._steps(data) / STEPS

    def write(self, data, factor):
        steps = factor_steps(factor)
        orig = steps == STEPS
        data[self.code_offset:self.code_offset + len(self.code_orig)] = (
            self.code_orig if orig else self._build(steps))
        data[self.call_offset:self.call_offset + len(self.call_orig)] = (
            self.call_orig if orig else self.call_new)
