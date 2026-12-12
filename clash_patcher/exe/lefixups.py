"""Tablica relokacji formatu LE (DOS/4GW).

Potrzebna przy przepisywaniu tekstow darow: gdy tekst zmienia dlugosc, trzeba przesunac
wskazniki do tekstow i razem z nimi wpisy relokacji, ktore loader gry sam poprawia.
"""
import struct


class LeFixups:
    """Tablica relokacji (fixupow) pliku LE - potrzebna, zeby zmienic wskaznik w danych gry.

    W pliku .exe wskaznik jest zapisany jako offset wewnatrz obiektu (sekcji). Prawdziwy adres
    wpisuje do pamieci loader DOS/4GW i bierze go NIE z tych bajtow, a z wpisu relokacji:
    dla kazdego wskaznika jest w tablicy relokacji wpis {gdzie, w ktorym obiekcie, jaki offset}.
    Zmiana samych bajtow w danych nic by wiec nie dala - loader nadpisalby je z powrotem.
    Dlatego program zmienia oba miejsca.

    Format naglowka LE: naglowek lezy pod offsetem z dworda 0x3C pliku,
    strony plikowe od pola 0x80, tablica relokacji stron od 0x68 (liczba_stron+1 dwordow,
    offsety w tablicy wpisow od 0x6C). Wpis:
        u8  typ         (dolne 4 bity; 0x20 = dalej lista zrodel)
        u8  flagi       (0x10 = 32-bitowy offset celu, 0x40 = 16-bitowy numer obiektu)
        s16 offset zrodla w stronie (albo u8 licznik + tyle s16, gdy typ & 0x20)
        u8/u16 numer obiektu
        u16/u32 offset celu (brak przy typie 2 - relokacji selektora)
    Wpis relokacji wskaznika lezacego na granicy stron jest wymieniony w obu stronach, dlatego
    `find` przeglada takze strone przed i po."""
    SRC_LIST = 0x20
    FLAG_TARGET32 = 0x10
    FLAG_OBJ16 = 0x40
    TYPE_SELECTOR = 0x02
    TYPE_OFFSET32 = 0x07
    # ile bajtow pod offsetem zrodla wpisuje loader (typ relokacji -> rozmiar)
    SRC_SIZE = {0x02: 2, 0x05: 2, 0x06: 6, 0x07: 4, 0x08: 4}

    def __init__(self, data):
        self.error = None
        self._cache = {}
        try:
            self._parse(data)
        except (struct.error, IndexError, ValueError) as e:
            self.error = f"nie udało się odczytać tablicy relokacji pliku: {e}"

    def _parse(self, data):
        le = struct.unpack_from("<I", data, 0x3C)[0]
        if bytes(data[le:le + 2]) != b"LE":
            raise ValueError(f"brak nagłówka LE pod 0x{le:X}")
        def field(off):
            return struct.unpack_from("<I", data, le + off)[0]

        self.pages = field(0x14)
        self.obj_page_table = le + field(0x48)
        self.fixup_page_table = le + field(0x68)
        self.fixup_records = le + field(0x6C)
        self.first_page = field(0x80)
        if self.pages < 1 or self.first_page >= len(data):
            raise ValueError("puste albo niespójne pola nagłówka")
        # strona logiczna (indeks w tablicy relokacji) -> strona plikowa i odwrotnie
        self.phys = [0] * (self.pages + 1)
        self.logical = {}
        for n in range(1, self.pages + 1):
            e = self.obj_page_table + (n - 1) * 4
            ph = (data[e] << 16) | (data[e + 1] << 8) | data[e + 2]
            self.phys[n] = ph
            self.logical.setdefault(ph, n)

    def page_offset(self, page):
        """Offset w pliku, pod ktory loader wczytuje strone logiczna `page`."""
        return self.first_page + (self.phys[page] - 1) * 0x1000

    def records(self, data, page):
        """Wpisy relokacji strony logicznej `page` jako lista slownikow.

        Wynik jest zapamietywany: rozmiary i pozycje wpisow sie nie zmieniaja (program zmienia
        tylko offsety celow, w miejscu), wiec raz odczytana lista pozostaje wazna."""
        if page in self._cache:
            return self._cache[page]
        start = struct.unpack_from("<I", data, self.fixup_page_table + (page - 1) * 4)[0]
        end = struct.unpack_from("<I", data, self.fixup_page_table + page * 4)[0]
        out, o, stop = [], self.fixup_records + start, self.fixup_records + end
        while o < stop:
            at = o
            typ, flags = data[o], data[o + 1]
            o += 2
            if typ & self.SRC_LIST:
                count = data[o]
                o += 1
                srcs = list(struct.unpack_from(f"<{count}h", data, o))
                o += 2 * count
            else:
                srcs = [struct.unpack_from("<h", data, o)[0]]
                o += 2
            if flags & self.FLAG_OBJ16:
                obj = struct.unpack_from("<H", data, o)[0]
                o += 2
            else:
                obj = data[o]
                o += 1
            target_at, target = None, None
            if (typ & 0x0F) != self.TYPE_SELECTOR:
                target_at = o
                if flags & self.FLAG_TARGET32:
                    target = struct.unpack_from("<I", data, o)[0]
                    o += 4
                else:
                    target = struct.unpack_from("<H", data, o)[0]
                    o += 2
            if o > stop:
                raise ValueError(f"wpis relokacji pod 0x{at:X} wychodzi za koniec listy strony {page}")
            out.append({"at": at, "type": typ & 0x0F, "flags": flags, "obj": obj,
                        "srcs": srcs, "target_at": target_at, "target": target})
        self._cache[page] = out
        return out

    def find(self, data, offset):
        """Wpisy relokacji, ktore wpisuja adres pod `offset` (offset w pliku)."""
        if self.error:
            return []
        page = self.logical.get((offset - self.first_page) // 0x1000 + 1)
        if page is None:
            return []
        out = []
        try:
            for p in (page - 1, page, page + 1):
                if not 1 <= p <= self.pages:
                    continue
                base = self.page_offset(p)
                for rec in self.records(data, p):
                    if any(base + src == offset for src in rec["srcs"]):
                        out.append(rec)
        except (struct.error, IndexError, ValueError) as e:
            self.error = f"nie udało się odczytać tablicy relokacji pliku: {e}"
            return []
        return out

    def sources_in(self, data, start, end):
        """Offsety w pliku z zakresu [start, end), pod ktore loader wpisuje jakis adres."""
        if self.error:
            return []
        first = self.logical.get((start - self.first_page) // 0x1000 + 1)
        last = self.logical.get((end - 1 - self.first_page) // 0x1000 + 1)
        if first is None or last is None:
            self.error = f"obszar 0x{start:X}–0x{end:X} nie leży w stronach pliku"
            return []
        out = []
        try:
            for p in range(max(1, first - 1), min(self.pages, last + 1) + 1):
                base = self.page_offset(p)
                for rec in self.records(data, p):
                    size = self.SRC_SIZE.get(rec["type"], 4)
                    for src in rec["srcs"]:
                        if base + src + size > start and base + src < end:
                            out.append(base + src)
        except (struct.error, IndexError, ValueError) as e:
            self.error = f"nie udało się odczytać tablicy relokacji pliku: {e}"
            return []
        return sorted(set(out))

    def write_target(self, data, rec, target):
        """Nowy offset celu we wpisie relokacji."""
        if rec["flags"] & self.FLAG_TARGET32:
            struct.pack_into("<I", data, rec["target_at"], target)
        else:
            if not 0 <= target <= 0xFFFF:
                raise ValueError(f"offset 0x{target:X} nie zmieści się w 16-bitowym wpisie "
                                 f"relokacji pod 0x{rec['at']:X}")
            struct.pack_into("<H", data, rec["target_at"], target)
