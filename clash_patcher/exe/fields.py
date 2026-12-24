"""Proste rodzaje znalezisk: wartosc w instrukcji, lista ID jednostek, tabela.

Kazde znalezisko ma te same trzy metody:
    read(data)        -> wartosc (struktura Pythona)
    write(data, val)  -> zapisuje wartosc do bytearray
    check(data)       -> None gdy bajty pod adresem wygladaja poprawnie, inaczej opis bledu

Bardziej zlozone rodzaje maja wlasne moduly: gifts.py, walls.py, cheats.py, codepatch.py.
"""
import struct

from clash_patcher.exe.gamedata import UNIT_COUNT


class Instr:
    """Wartosc natychmiastowa w instrukcji maszynowej (np. 'BA 04 00 00 00' = mov edx,4).
    `at` - offset poczatku instrukcji, `prefix` - oczekiwane bajty kodu operacji,
    wartosc lezy zaraz za prefiksem (1 bajt)."""

    def __init__(self, at, prefix):
        self.at = at
        self.prefix = bytes.fromhex(prefix)

    @property
    def value_offset(self):
        return self.at + len(self.prefix)

    def check(self, data):
        got = bytes(data[self.at:self.at + len(self.prefix)])
        if got != self.prefix:
            return f"0x{self.at:X}: oczekiwano {self.prefix.hex(' ').upper()}, jest {got.hex(' ').upper()}"
        return None

    def read(self, data):
        return data[self.value_offset]

    def write(self, data, v):
        data[self.value_offset] = v & 0xFF


class Instr32:
    """Wartosc 32-bitowa ze znakiem w instrukcji (np. 'BA 9C FF FF FF' = mov edx,-100).
    Jak Instr, ale wartosc zajmuje 4 bajty - potrzebne przy liczbach ujemnych i wiekszych od 255."""

    def __init__(self, at, prefix):
        self.at = at
        self.prefix = bytes.fromhex(prefix)

    @property
    def value_offset(self):
        return self.at + len(self.prefix)

    def check(self, data):
        got = bytes(data[self.at:self.at + len(self.prefix)])
        if got != self.prefix:
            return f"0x{self.at:X}: oczekiwano {self.prefix.hex(' ').upper()}, jest {got.hex(' ').upper()}"
        return None

    def read(self, data):
        return struct.unpack_from("<i", data, self.value_offset)[0]

    def write(self, data, v):
        struct.pack_into("<i", data, self.value_offset, int(v))


class UnitDwordList:
    """Tablica ID jednostek po 4 bajty (jak w swiatyni / porcie) + liczba losowanych pozycji
    zapisana w kodzie jako 'mov edx, N-1'."""
    kind = "dword_list"

    def __init__(self, key, title, offset, size, count_instr, note="", expected=None, details=""):
        self.key, self.title, self.note, self.details = key, title, note, details
        self.offset, self.size, self.count_instr = offset, size, count_instr
        self.expected = expected   # oryginalne wartosci (do kontroli i przywracania)

    def check(self, data):
        err = self.count_instr.check(data) if self.count_instr else None
        if err:
            return err
        for i in range(self.size):
            v = struct.unpack_from("<I", data, self.offset + 4 * i)[0]
            if v >= UNIT_COUNT:
                return f"0x{self.offset + 4 * i:X}: wartość {v} nie jest ID jednostki"
        return None

    def read(self, data):
        units = [struct.unpack_from("<I", data, self.offset + 4 * i)[0] for i in range(self.size)]
        active = self.count_instr.read(data) + 1 if self.count_instr else self.size
        return {"units": units, "active": active}

    def write(self, data, val):
        for i, u in enumerate(val["units"][:self.size]):
            struct.pack_into("<I", data, self.offset + 4 * i, u)
        if self.count_instr:
            active = max(1, min(self.size, val["active"]))
            self.count_instr.write(data, active - 1)


class UnitByteSet:
    """Lista ID jednostek po 1 bajcie zakonczona 0xFF (kuznia / warsztat).
    `capacity` - liczba bajtow, ktore mozna zajac lacznie z 0xFF."""
    kind = "byte_set"

    def __init__(self, key, title, offset, capacity, note=""):
        self.key, self.title, self.note = key, title, note
        self.offset, self.capacity = offset, capacity

    @property
    def max_units(self):
        return self.capacity - 1

    def check(self, data):
        chunk = bytes(data[self.offset:self.offset + self.capacity])
        if 0xFF not in chunk:
            return f"0x{self.offset:X}: brak znacznika końca listy (FF)"
        for b in chunk[:chunk.index(0xFF)]:
            if b >= UNIT_COUNT:
                return f"0x{self.offset:X}: bajt {b:02X} nie jest ID jednostki"
        return None

    def read(self, data):
        out = []
        for i in range(self.capacity):
            b = data[self.offset + i]
            if b == 0xFF:
                break
            out.append(b)
        return out

    def write(self, data, units):
        units = list(dict.fromkeys(units))[:self.max_units]
        buf = bytes(units) + b"\xFF"
        buf += b"\x00" * (self.capacity - len(buf))
        data[self.offset:self.offset + self.capacity] = buf


class LinkedValue:
    """Jedna liczba zapisana w kilku instrukcjach naraz (np. koszt PA i warunek 'ma co najmniej PA')."""
    kind = "linked_value"

    def __init__(self, key, title, instrs, lo, hi, note=""):
        self.key, self.title, self.note = key, title, note
        self.instrs, self.lo, self.hi = instrs, lo, hi

    def check(self, data):
        for ins in self.instrs:
            err = ins.check(data)
            if err:
                return err
        return None

    def read(self, data):
        return self.instrs[0].read(data)

    def write(self, data, v):
        for ins in self.instrs:
            ins.write(data, v)


class CostWithMinimum:
    """Koszt (odejmowana liczba) + wymagane minimum (warunki 'cmp eax, N').
    `clamped` - czy gra sama pilnuje, zeby nie zejsc ponizej zera. Tylko laczenie w wersji Windows
    (0x410130 obcina kare do PA jednostki); w DOS (0x25B8C) i przy dzieleniu jest zwykle 'sub byte',
    wiec PA mniejsze od kosztu przekreca sie na ok. 250."""
    kind = "cost_min"

    def __init__(self, key, title, cost, minimums, clamped, lo=0, hi=100, note="", details=""):
        self.key, self.title, self.note, self.details = key, title, note, details
        self.cost, self.minimums, self.clamped = cost, minimums, clamped
        self.lo, self.hi = lo, hi

    @property
    def instrs(self):
        return [self.cost] + self.minimums

    def check(self, data):
        for ins in self.instrs:
            err = ins.check(data)
            if err:
                return err
        return None

    def read(self, data):
        return {"cost": self.cost.read(data), "min": self.minimums[0].read(data)}

    def write(self, data, val):
        self.cost.write(data, val["cost"])
        for ins in self.minimums:
            ins.write(data, val["min"])


class TechTable:
    """Minimalny poziom zaawansowania do produkcji - 2 bajty w rekordzie typu jednostki.
    rekord = base + typ * stride; bajt +off_castle (budynek typu 2), +off_other (pozostale)."""
    kind = "tech_table"

    def __init__(self, key, title, base, stride=0x58, off_type2=0x4B, off_other=0x4C, note=""):
        self.key, self.title, self.note = key, title, note
        self.base, self.stride = base, stride
        self.off_type2, self.off_other = off_type2, off_other

    def addr(self, uid, type2):
        return self.base + uid * self.stride + (self.off_type2 if type2 else self.off_other)

    def check(self, data):
        for uid in range(UNIT_COUNT):
            for t2 in (True, False):
                if data[self.addr(uid, t2)] > 7:
                    return f"0x{self.addr(uid, t2):X}: wartość spoza zakresu poziomów"
        return None

    def read(self, data):
        return {uid: (data[self.addr(uid, False)], data[self.addr(uid, True)]) for uid in range(UNIT_COUNT)}

    def write(self, data, val):
        for uid, (other, type2) in val.items():
            data[self.addr(uid, False)] = other & 0xFF
            data[self.addr(uid, True)] = type2 & 0xFF
