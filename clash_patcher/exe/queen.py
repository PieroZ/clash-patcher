"""Krolowa: prog sily krolestwa, przy ktorym przychodzi posel, i powrot posla po odmowie,
a do tego proste ustawienia krolowej z jednego miejsca w pliku.

Ustawienia siedza w kodzie krolowej, wolanym na poczatku kazdej tury gracza (plik 0xA47A4
w wersji DOS). Adresy i bajty leza w profilu wersji gry. Klasy:
    QueenStrength   - minimalna sila krolestwa (cmp eax, N)
    QueenRetry      - powrot posla po odmowie (nowy kod)
    QueenValue      - jedna liczba w instrukcji (nastroj po slubie / po potomku, dlugosc zarazy)
    QueenInterval   - losowanie Random(min, max) liczby tur (zachcianka, slub, komputer)
    QueenWhimCosts  - koszt 25 zachcianek (tabela uint16)
    QueenHeirSex    - szansa na corke (cmp po Random(0, 100))
    QueenFlight     - zemsta odchodzacej krolowej (tablica skokow z wpisami relokacji)
"""
import struct

from clash_patcher.exe.lefixups import LeFixups


class QueenStrength:
    """Minimalna sila krolestwa, przy ktorej przychodzi posel z propozycja malzenstwa.

    W kodzie: 'cmp eax, N' (3D + dword ze znakiem) zaraz po wolaniu funkcji liczacej sile
    krolestwa i 'jl' (mniej niz N = w tej turze bez posla). `instr` to Instr32 tej instrukcji,
    `context` lista (offset, bajty_hex) bajtow wokol niej, ktore musza wygladac jak w oryginale."""
    kind = "queen_strength"
    ORIGINAL = 1000
    MIN, MAX = 0, 99999

    def __init__(self, key, title, instr, context, note="", details=""):
        self.key, self.title, self.note, self.details = key, title, note, details
        self.instr = instr
        self.context = [(off, bytes.fromhex(hx)) for off, hx in context]

    def check(self, data):
        err = self.instr.check(data)
        if err:
            return err
        for off, want in self.context:
            got = bytes(data[off:off + len(want)])
            if got != want:
                return f"0x{off:X}: oczekiwano {want.hex(' ').upper()}, jest {got.hex(' ').upper()}"
        v = self.instr.read(data)
        if not self.MIN <= v <= self.MAX:
            return f"0x{self.instr.value_offset:X}: wartość {v} spoza zakresu {self.MIN}–{self.MAX}"
        return None

    def read(self, data):
        return self.instr.read(data)

    def write(self, data, value):
        self.instr.write(data, max(self.MIN, min(self.MAX, int(value))))


class QueenRetry:
    """Po odmowie posel wraca co N tur (wartosc: {"on": bool, "turns": N}).

    sites:  lista (offset, oryginalne_bajty_hex, szablon_hex) nowego kodu dla N >= 2; MARK
            w szablonie to N jako dword little endian.
    single: (offset, oryginalne_bajty_hex, nowe_bajty_hex) - jednobajtowa wersja dla N = 1
            (dawny przelacznik z zakladki "Poprawki"); musi lezec w jednym z miejsc `sites`.
    Wylaczone = oryginalne bajty wszystkich miejsc."""
    kind = "queen_retry"
    MIN_TURNS, MAX_TURNS = 1, 255
    DEFAULT_TURNS = 5
    MARK = "NNNNNNNN"

    def __init__(self, key, title, sites, single, note="", details=""):
        self.key, self.title, self.note, self.details = key, title, note, details
        self.sites = [(off, bytes.fromhex(orig), tpl.replace(" ", "")) for off, orig, tpl in sites]
        soff, sorig, snew = single
        self.single = (soff, bytes.fromhex(sorig), bytes.fromhex(snew))
        for off, orig, tpl in self.sites:
            assert len(self._code(tpl, self.MIN_TURNS)) == len(orig), hex(off)
        assert sum(tpl.count(self.MARK) for _, _, tpl in self.sites) == 1, key
        assert len(self.single[1]) == len(self.single[2]), key
        assert any(off <= soff and soff + len(self.single[1]) <= off + len(orig)
                   and orig[soff - off:soff - off + len(self.single[1])] == self.single[1]
                   for off, orig, _ in self.sites), key

    def _code(self, tpl, turns):
        return bytes.fromhex(tpl.replace(self.MARK, struct.pack("<I", turns).hex()))

    @property
    def turns_offset(self):
        """Offset w pliku dworda z liczba tur w nowym kodzie."""
        for off, _, tpl in self.sites:
            if self.MARK in tpl:
                return off + tpl.index(self.MARK) // 2
        raise AssertionError(self.key)

    def layout(self, turns):
        """{offset: bajty} wszystkich miejsc: 0 = oryginal, 1 = jeden bajt, >= 2 = nowy kod."""
        if turns >= 2:
            return {off: self._code(tpl, turns) for off, _, tpl in self.sites}
        out = {off: bytearray(orig) for off, orig, _ in self.sites}
        if turns == 1:
            soff, sorig, snew = self.single
            for off, buf in out.items():
                if off <= soff < off + len(buf):
                    buf[soff - off:soff - off + len(snew)] = snew
        return {off: bytes(buf) for off, buf in out.items()}

    def _matches(self, data, layout):
        return all(bytes(data[off:off + len(b)]) == b for off, b in layout.items())

    def turns_in(self, data):
        """Liczba tur zapisana w pliku: 0 = oryginal, None = bajty nieznane."""
        for turns in (0, 1):
            if self._matches(data, self.layout(turns)):
                return turns
        n = struct.unpack_from("<I", data, self.turns_offset)[0]
        if 2 <= n <= self.MAX_TURNS and self._matches(data, self.layout(n)):
            return n
        return None

    def check(self, data):
        if self.turns_in(data) is None:
            return (f"0x{self.sites[0][0]:X}: kod królowej nie wygląda ani jak oryginał, "
                    "ani jak znana zmiana")
        return None

    def read(self, data):
        n = self.turns_in(data)
        return {"on": n > 0, "turns": n if n > 0 else self.DEFAULT_TURNS}

    def write(self, data, value):
        n = max(self.MIN_TURNS, min(self.MAX_TURNS, int(value["turns"]))) if value["on"] else 0
        for off, b in self.layout(n).items():
            data[off:off + len(b)] = b


def _context_error(data, context):
    """Pierwszy niezgodny fragment (offset, bajty) albo None."""
    for off, want in context:
        got = bytes(data[off:off + len(want)])
        if got != want:
            return f"0x{off:X}: oczekiwano {want.hex(' ').upper()}, jest {got.hex(' ').upper()}"
    return None


class QueenValue:
    """Jedna liczba krolowej w instrukcji (Instr albo Instr32) z kontrola bajtow wokol.

    Uzywane dla nastroju krolowej po slubie ('mov byte [eax+0x22883], N') i po narodzinach
    potomka oraz dla dlugosci zarazy ('or byte [...], N'). `context` to lista (offset, bajty_hex)
    bajtow wokol instrukcji, ktore musza wygladac jak w oryginale."""
    kind = "queen_value"

    def __init__(self, key, title, instr, context, original, lo, hi, note="", details=""):
        self.key, self.title, self.note, self.details = key, title, note, details
        self.instr = instr
        self.context = [(off, bytes.fromhex(hx)) for off, hx in context]
        self.original, self.lo, self.hi = original, lo, hi

    def check(self, data):
        err = self.instr.check(data) or _context_error(data, self.context)
        if err:
            return err
        v = self.instr.read(data)
        if not self.lo <= v <= self.hi:
            return f"0x{self.instr.value_offset:X}: wartość {v} spoza zakresu {self.lo}–{self.hi}"
        return None

    def read(self, data):
        return self.instr.read(data)

    def write(self, data, value):
        self.instr.write(data, max(self.lo, min(self.hi, int(value))))


class QueenInterval:
    """Losowanie Random(min, max) liczby tur: 'mov edx, MAX' + 'mov eax, MIN' + 'call Random'.

    `min_instr` to Instr32(at, "B8"), `max_instr` to Instr32(at, "BA"). Wartosc to
    {"min": a, "max": b}; oryginal w grze to 5 i 8. Random dzieli przez max + 1 - min, wiec
    max nie moze byc mniejsze od min."""
    kind = "queen_interval"
    ORIGINAL = {"min": 5, "max": 8}

    def __init__(self, key, title, min_instr, max_instr, context, lo, hi=255, note="", details=""):
        self.key, self.title, self.note, self.details = key, title, note, details
        self.min_instr, self.max_instr = min_instr, max_instr
        self.context = [(off, bytes.fromhex(hx)) for off, hx in context]
        self.lo, self.hi = lo, hi

    def check(self, data):
        err = (self.min_instr.check(data) or self.max_instr.check(data)
               or _context_error(data, self.context))
        if err:
            return err
        a, b = self.min_instr.read(data), self.max_instr.read(data)
        if not self.lo <= a <= b <= self.hi:
            return (f"0x{self.min_instr.value_offset:X}: przedział {a}–{b} spoza zakresu "
                    f"{self.lo}–{self.hi}")
        return None

    def read(self, data):
        return {"min": self.min_instr.read(data), "max": self.max_instr.read(data)}

    def write(self, data, value):
        a = max(self.lo, min(self.hi, int(value["min"])))
        b = max(a, min(self.hi, int(value["max"])))
        self.min_instr.write(data, a)
        self.max_instr.write(data, b)


class QueenWhimCosts:
    """Koszt 25 zachcianek: uint16 na poczatku kazdego 14-bajtowego wpisu tabeli
    (dalej trzy wskazniki do tekstow). Koszt 0 pozwalalby "zaplacic" graczowi bez zlota,
    a kod wydawania zlota dzieli przez liczbe zamkow ze zlotem - dlatego minimum to 1."""
    kind = "queen_whim_costs"
    COUNT, STRIDE = 25, 14
    MIN, MAX = 1, 9999
    ORIGINAL = (30, 50, 200, 70, 25, 100, 100, 100, 100, 100, 20, 300, 70, 70, 70, 70, 35, 70, 500,
                50, 40, 150, 50, 50, 20)

    def __init__(self, key, title, offset, note="", details=""):
        self.key, self.title, self.note, self.details = key, title, note, details
        self.offset = offset

    def entry_offset(self, i):
        return self.offset + i * self.STRIDE

    def check(self, data):
        if self.entry_offset(self.COUNT - 1) + 2 > len(data):
            return f"0x{self.offset:X}: tabela zachcianek wychodzi poza plik"
        for i in range(self.COUNT):
            v = struct.unpack_from("<H", data, self.entry_offset(i))[0]
            if not self.MIN <= v <= self.MAX:
                return (f"0x{self.entry_offset(i):X}: koszt {v} spoza zakresu "
                        f"{self.MIN}–{self.MAX}")
        return None

    def read(self, data):
        return [struct.unpack_from("<H", data, self.entry_offset(i))[0] for i in range(self.COUNT)]

    def write(self, data, costs):
        for i, c in enumerate(list(costs)[:self.COUNT]):
            struct.pack_into("<H", data, self.entry_offset(i), max(self.MIN, min(self.MAX, int(c))))


class QueenHeirSex:
    """Szansa na corke: 'cmp eax, imm8' + 'jbe/jb +6' po Random(0, 100) (101 wynikow).

    Oryginal: 'cmp eax, 50 / jbe' = wyniki 0..50 daja corke, czyli 51 z 101. Wartosc to
    liczba D wynikow dajacych corke (0..101): D = 51 zostaje oryginalnymi bajtami, inne D to
    'cmp eax, D / jb'. `at` - offset 'cmp'; `context` - bajty wokol (offset, hex)."""
    kind = "queen_heir_sex"
    ORIGINAL, OUTCOMES, MIN, MAX = 51, 101, 0, 101
    JBE, JB = 0x76, 0x72

    def __init__(self, key, title, at, context, note="", details=""):
        self.key, self.title, self.note, self.details = key, title, note, details
        self.at = at
        self.context = [(off, bytes.fromhex(hx)) for off, hx in context]

    @property
    def value_offset(self):
        return self.at + 2

    @property
    def opcode_offset(self):
        return self.at + 3

    def _decode(self, data):
        """Liczba D albo None, gdy bajty nie pasuja do zadnej znanej postaci."""
        imm, op = data[self.value_offset], data[self.opcode_offset]
        if op == self.JBE and imm <= self.OUTCOMES - 1:
            return imm + 1
        if op == self.JB and imm <= self.MAX:
            return imm
        return None

    def check(self, data):
        a = self.at
        if bytes(data[a:a + 2]) != b"\x83\xf8" or data[a + 4] != 0x06 \
                or data[self.opcode_offset] not in (self.JBE, self.JB):
            return f"0x{a:X}: oczekiwano 83 F8 xx 76/72 06, jest {bytes(data[a:a + 5]).hex(' ').upper()}"
        err = _context_error(data, self.context)
        if err:
            return err
        if self._decode(data) is None:
            return f"0x{self.value_offset:X}: wartość {data[self.value_offset]} spoza zakresu"
        return None

    def read(self, data):
        return self._decode(data)

    def write(self, data, value):
        d = max(self.MIN, min(self.MAX, int(value)))
        if d == self.ORIGINAL:
            data[self.value_offset], data[self.opcode_offset] = self.ORIGINAL - 1, self.JBE
        else:
            data[self.value_offset], data[self.opcode_offset] = d, self.JB


class QueenFlight:
    """Zemsta krolowej: 4-wpisowa tablica skokow instrukcji wyboru (kazdy wpis z wlasnym wpisem
    relokacji).

    Przy odejsciu gra losuje 0..3 i skacze przez tablice do jednego z czterech przypadkow
    (0 = tylko odchodzi, 1 = zabiera zloto, 2 = zaraza, 3 = pali zamek). Wartosc to lista
    4 liczb 0..3: przypadek dla kazdego wyniku losowania. `table` - offset tablicy w pliku,
    `labels` - offsety (w obiekcie kodu) czterech przypadkow. Wpis tablicy to adres, wiec zmiana
    wymaga tez zmiany celu we wpisie relokacji."""
    kind = "queen_flight"
    ORIGINAL = (0, 1, 2, 3)
    SLOTS = 4
    CODE_FILE = 0x49400

    def __init__(self, key, title, table, labels, note="", details=""):
        self.key, self.title, self.note, self.details = key, title, note, details
        self.table, self.labels = table, tuple(labels)
        assert len(self.labels) == self.SLOTS, key

    def slot_offset(self, k):
        return self.table + 4 * k

    def case_offset(self, outcome):
        return self.labels[outcome] + self.CODE_FILE

    def _record(self, fx, data, k):
        recs = fx.find(data, self.slot_offset(k))
        if len(recs) != 1:
            return None
        r = recs[0]
        if r["type"] != LeFixups.TYPE_OFFSET32 or r["obj"] != 1 \
                or not r["flags"] & LeFixups.FLAG_TARGET32:
            return None
        return r

    def check(self, data):
        fx = LeFixups(data)
        if fx.error:
            return fx.error
        for k in range(self.SLOTS):
            off = self.slot_offset(k)
            v = struct.unpack_from("<I", data, off)[0]
            if v not in self.labels:
                return f"0x{off:X}: wartość 0x{v:X} nie jest żadnym z przypadków zemsty"
            r = self._record(fx, data, k)
            if r is None:
                return f"0x{off:X}: brak jednego 32-bitowego wpisu relokacji do obiektu 1"
            if r["target"] != v:
                return f"0x{off:X}: cel wpisu relokacji (0x{r['target']:X}) różni się od wartości"
        return None

    def read(self, data):
        return [self.labels.index(struct.unpack_from("<I", data, self.slot_offset(k))[0])
                for k in range(self.SLOTS)]

    def write(self, data, outcomes):
        fx = LeFixups(data)
        outs = list(outcomes)[:self.SLOTS]
        for k, o in enumerate(outs):
            o = max(0, min(self.SLOTS - 1, int(o)))
            struct.pack_into("<I", data, self.slot_offset(k), self.labels[o])
            r = self._record(fx, data, k)
            if r is not None:
                fx.write_target(data, r, self.labels[o])
