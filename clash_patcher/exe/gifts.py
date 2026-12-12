"""Dary swiatyn i miejsc kultu: tabele losowania, ich teksty i sila darow."""
import struct

from clash_patcher.exe.gamedata import GIFT_COUNT
from clash_patcher.exe.lefixups import LeFixups
from clash_patcher.exe.mazovia import mazovia_decode, mazovia_encode, mazovia_text


class GiftTable:
    """Jedna z czterech tabel losowania darow swiatyni / miejsca kultu.

    Wpis ma 24 bajty: {i32 numer daru, i32 waga, i32 obrazek, 3 wskazniki na tekst (PL, EN, DE)}.
    Lista konczy sie wpisem, ktorego numer daru to -1. Cztery tabele leza w pliku jedna za druga,
    wiec liczby wpisow nie da sie zmienic bez przenoszenia tabel - edytowalne sa numer daru,
    waga i obrazek kazdego istniejacego wpisu.

    Tabele wybiera kod wejscia do swiatyni (0x95535) po religii gracza i po tym, czy jest czlowiekiem.
    Losowanie (0x9502C) sumuje wagi (S), bierze r = Random(0, S-1) i wybiera
    pierwszy wpis, dla ktorego suma wag do niego wlacznie jest >= r. Dlatego r = 0 zawsze trafia
    w pierwszy wpis (ma o jedna szanse wiecej, niz wynika z wagi), a ostatni wpis traci jedna
    szanse - metoda `chances` liczy to dokladnie tak samo jak gra.

    Numer daru nie ma nic wspolnego z tekstem wpisu, wiec po zmianie efektu komunikat w grze
    zostaje stary. Same teksty edytuje GiftTexts - wszystkie cztery tabele dziela jeden obszar
    bajtow, wiec jest to jedno osobne znalezisko."""
    kind = "gift_table"
    STRIDE = 24
    MAX_ENTRIES = 32
    MAX_WEIGHT = 999
    MIN_SPRITE, MAX_SPRITE = -1, 63

    def __init__(self, key, title, offset, text_delta, human, note=""):
        self.key, self.title, self.note = key, title, note
        self.offset, self.text_delta = offset, text_delta
        self.human = human     # czy to tabela gracza (dotyczy jej przelosowanie w misjach 2/6/12/16)

    def entry_offset(self, i):
        return self.offset + i * self.STRIDE

    def count(self, data):
        """Liczba wpisow przed znacznikiem konca (-1)."""
        n = 0
        while n <= self.MAX_ENTRIES:
            off = self.entry_offset(n)
            if off + 4 > len(data) or struct.unpack_from("<i", data, off)[0] == -1:
                break
            n += 1
        return n

    def check(self, data):
        n = 0
        while True:
            off = self.entry_offset(n)
            if n > self.MAX_ENTRIES:
                return f"0x{self.offset:X}: brak końca listy (-1) w pierwszych {self.MAX_ENTRIES} wpisach"
            if off + self.STRIDE > len(data):
                return f"0x{self.offset:X}: tabela wychodzi za koniec pliku"
            gift, weight, sprite = struct.unpack_from("<iii", data, off)
            if gift == -1:
                break
            if not 0 <= gift < GIFT_COUNT:
                return f"0x{off:X}: {gift} nie jest numerem daru (0–{GIFT_COUNT - 1})"
            if not 0 <= weight <= self.MAX_WEIGHT:
                return f"0x{off + 4:X}: waga {weight} poza zakresem 0–{self.MAX_WEIGHT}"
            if not self.MIN_SPRITE <= sprite <= self.MAX_SPRITE:
                return f"0x{off + 8:X}: obrazek {sprite} poza zakresem " \
                       f"{self.MIN_SPRITE}–{self.MAX_SPRITE}"
            n += 1
        if n == 0:
            return f"0x{self.offset:X}: tabela jest pusta"
        return None

    def texts(self, data, i):
        """Trzy teksty wpisu (polski, angielski, niemiecki)."""
        off = self.entry_offset(i) + 12
        out = []
        for k in range(3):
            ptr = struct.unpack_from("<I", data, off + 4 * k)[0]
            out.append(mazovia_text(data, ptr + self.text_delta) if ptr else "")
        return out

    def read(self, data):
        entries = []
        for i in range(self.count(data)):
            gift, weight, sprite = struct.unpack_from("<iii", data, self.entry_offset(i))
            entries.append({"gift": gift, "weight": weight, "sprite": sprite,
                            "texts": self.texts(data, i)})
        return entries

    def write(self, data, entries):
        for i in range(min(len(entries), self.count(data))):
            e = entries[i]
            struct.pack_into(
                "<iii", data, self.entry_offset(i),
                max(0, min(GIFT_COUNT - 1, e["gift"])),
                max(0, min(self.MAX_WEIGHT, e["weight"])),
                max(self.MIN_SPRITE, min(self.MAX_SPRITE, e["sprite"])))

    @staticmethod
    def chances(weights):
        """Ile z S losowan trafia w kazdy wpis - dokladnie jak w kodzie gry (0x9502C).

        Wpis i jest wybrany dla r = 0 (zawsze wpis 0) oraz dla
        suma(0..i-1) < r <= suma(0..i), przy r z zakresu 0..S-1."""
        total = sum(weights)
        out, acc = [], 0
        for w in weights:
            out.append(max(0, min(acc + w, total - 1) - acc))
            acc += w
        if out:
            out[0] += 1
        return out


class GiftTexts:
    """Teksty darow wszystkich czterech tabel - jeden wspolny obszar bajtow w pliku.

    Wpis tabeli ma trzy wskazniki na tekst: polski, angielski i trzeci (w tym pliku zawsze
    pusty - gra wybiera go po numerze jezyka, a polska wersja ma numer 0, czyli tekst polski).
    Wszystkie 168 wskaznikow prowadza w jeden ciagly obszar, ktory w oryginale jest wypelniony
    co do bajtu: zadnego tekstu nie da sie wydluzyc w miejscu.

    Dlatego przy zapisie program uklada cala pule od nowa: teksty jeden za drugim, powtarzajace
    sie tylko raz (w oryginale powtorzen jest 56, same puste trzecie teksty to 56 bajtow -
    po ulozeniu oryginal zajmuje 6 978 z 14 732 bajtow, czyli na dluzsze teksty jest ponad
    dwa razy tyle miejsca, ile zajmuja). Kazdy wskaznik to dwa miejsca do zmiany: dword we
    wpisie tabeli i offset celu w tablicy relokacji LE (patrz LeFixups).

    Czego program nie robi: nie przenosi puli ani jej nie powieksza. Offsety w relokacjach tych
    wskaznikow sa 16-bitowe, a cala pula lezy ponizej 0x10000 obiektu danych - wyjscie poza nia
    wymagaloby 32-bitowych wpisow, czyli przesuniecia calej tablicy relokacji."""
    kind = "gift_texts"
    LANG_COUNT = 3

    def __init__(self, key, title, tables, pool, text_delta, note=""):
        self.key, self.title, self.note = key, title, note
        self.tables = tables                      # lista GiftTable korzystajacych z tej puli
        self.pool_start, self.pool_end = pool      # offsety w pliku: [start, end)
        self.text_delta = text_delta

    @property
    def pool_size(self):
        return self.pool_end - self.pool_start

    def pointers(self, data):
        """Lista (tabela, numer wpisu, numer jezyka, offset wskaznika w pliku, wskaznik)."""
        out = []
        for t in self.tables:
            for i in range(t.count(data)):
                for k in range(self.LANG_COUNT):
                    at = t.entry_offset(i) + 12 + 4 * k
                    out.append((t, i, k, at, struct.unpack_from("<I", data, at)[0]))
        return out

    def text_at(self, data, ptr):
        """(offset w pliku, bajty) tekstu, na ktory pokazuje wskaznik `ptr`."""
        off = ptr + self.text_delta
        end = off
        while end < len(data) and data[end] != 0:
            end += 1
        return off, bytes(data[off:end])

    def check(self, data):
        if self.pool_end > len(data):
            return f"0x{self.pool_start:X}: obszar tekstów wychodzi za koniec pliku"
        fx = LeFixups(data)
        if fx.error:
            return fx.error
        for t, i, k, at, ptr in self.pointers(data):
            if ptr == 0:
                return f"0x{at:X}: wpis {i + 1} tabeli „{t.title}” nie ma tekstu {k + 1}"
            off, raw = self.text_at(data, ptr)
            if not (self.pool_start <= off and off + len(raw) + 1 <= self.pool_end):
                return (f"0x{at:X}: tekst {k + 1} wpisu {i + 1} tabeli „{t.title}” leży pod "
                        f"0x{off:X}, poza obszarem tekstów darów "
                        f"(0x{self.pool_start:X}–0x{self.pool_end:X})")
            recs = fx.find(data, at)
            if fx.error:
                return fx.error
            if not recs:
                return f"0x{at:X}: brak wpisu relokacji dla wskaźnika tekstu"
            for rec in recs:
                if rec["type"] != LeFixups.TYPE_OFFSET32 or rec["target"] != ptr:
                    return (f"0x{at:X}: wpis relokacji pod 0x{rec['at']:X} nie wygląda jak "
                            f"32-bitowy wskaźnik na ten tekst")
        used = fx.sources_in(data, self.pool_start, self.pool_end)
        if fx.error:
            return fx.error
        if used:
            return (f"0x{used[0]:X}: w obszarze tekstów darów loader wpisuje adres "
                    f"(tekst zostałby nadpisany)")
        return None

    def read(self, data):
        """{klucz tabeli: [[tekst polski, angielski, trzeci], ...]}"""
        out = {t.key: [] for t in self.tables}
        for t, i, k, at, ptr in self.pointers(data):
            row = out[t.key]
            if k == 0:
                row.append([])
            row[i].append(mazovia_decode(self.text_at(data, ptr)[1]))
        return out

    def layout(self, data, texts):
        """(offset w pliku kazdego tekstu, ile bajtow zajmie cala pula) dla podanych tekstow.

        Teksty takie same dostaja jeden wspolny offset - gra ich nie zapisuje, wiec dzielenie
        bajtow jest dla niej niewidoczne."""
        offsets, off = {}, self.pool_start
        for t, i, k, at, ptr in self.pointers(data):
            raw = self._raw(texts, t, i, k, data, ptr)
            if raw not in offsets:
                offsets[raw] = off
                off += len(raw) + 1               # + bajt zerowy koncza tekst
        return offsets, off - self.pool_start

    def _raw(self, texts, t, i, k, data, ptr):
        """Bajty tekstu do zapisania: z podanych tekstow, a gdy ich tam nie ma - z pliku."""
        rows = texts.get(t.key) if texts else None
        if rows is not None and i < len(rows) and k < len(rows[i]):
            return mazovia_encode(rows[i][k])[0]
        return self.text_at(data, ptr)[1]

    def used(self, data, texts):
        return self.layout(data, texts)[1]

    def write(self, data, texts):
        if self.read(data) == texts:
            return                                # nic nie zmieniono - nie ruszamy pliku
        offsets, used = self.layout(data, texts)
        if used > self.pool_size:
            raise ValueError(f"Teksty darów zajmują {used} bajtów, a w pliku jest na nie miejsce "
                             f"na {self.pool_size} bajtów. Trzeba skrócić któryś tekst.")
        fx = LeFixups(data)
        if fx.error:
            raise ValueError(fx.error)
        plan = [(at, self._raw(texts, t, i, k, data, ptr))
                for t, i, k, at, ptr in self.pointers(data)]
        data[self.pool_start:self.pool_end] = bytes(self.pool_size)
        for raw, off in offsets.items():
            data[off:off + len(raw)] = raw        # bajt zerowy jest juz na swoim miejscu
        for at, raw in plan:
            ptr = offsets[raw] - self.text_delta
            struct.pack_into("<I", data, at, ptr)
            for rec in fx.find(data, at):
                fx.write_target(data, rec, ptr)


class GiftAmount:
    """Jedna liczba wpisana wprost w kod obslugi darow (0x950DB i 0x94AFF)."""

    def __init__(self, key, gift, label, instr, lo, hi, unit="", note=""):
        self.key, self.gift, self.label = key, gift, label
        self.instr, self.lo, self.hi = instr, lo, hi
        self.unit, self.note = unit, note


class GiftAmounts:
    """Sila darow: liczby, ktore gra ma wpisane w kodzie.

    Gra nie trzyma ich w zadnej tabeli - sa to operandy instrukcji w kodzie
    wykonujacym dar (0x950DB, instrukcja wyboru z 16 przypadkami) i w kodzie tworzacym nowy
    oddzial (0x94AFF, losowanie 1-5 jednostek).
    Te same liczby obowiazuja gracza i komputer, bo oba przechodza przez te funkcje; dotycza tez
    zakopanych skarbow, ktore korzystaja z tych samych numerow darow."""
    kind = "gift_amounts"
    # Kod dodajacy zmeczenie (0x61C1D jedna jednostka, 0x61CAF caly oddzial) dodaje do bajtu ze
    # znakiem i dopiero potem przycina do 0..100, wiec dodanie wiecej niz 27 przekreca bajt
    # jednostkom o duzym zmeczeniu i zeruje im zmeczenie. Naprawia to CodePatch "tiredness_add",
    # dlatego gdy jest wgrany, program nie ostrzega przy wiekszych wartosciach.
    TIREDNESS_SAFE_ADD = 27

    def __init__(self, key, title, amounts, note="", details=""):
        self.key, self.title, self.note, self.details = key, title, note, details
        self.amounts = amounts

    def by_gift(self, gift):
        return [a for a in self.amounts if a.gift == gift]

    def get(self, key):
        for a in self.amounts:
            if a.key == key:
                return a
        return None

    def check(self, data):
        for a in self.amounts:
            err = a.instr.check(data)
            if err:
                return f"{a.key}: {err}"
        return None

    def read(self, data):
        return {a.key: a.instr.read(data) for a in self.amounts}

    def write(self, data, val):
        for a in self.amounts:
            if a.key in val:
                a.instr.write(data, max(a.lo, min(a.hi, val[a.key])))
