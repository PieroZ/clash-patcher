"""Teksty krolowej: 41 trojek wskaznikow {polski, angielski, trzeci} w kilku obszarach pliku."""
import struct

from clash_patcher.exe.lefixups import LeFixups
from clash_patcher.exe.mazovia import mazovia_decode, mazovia_encode


class QueenTexts:
    """Teksty krolowej: zaloty, nastroj na dworze, odejscie, zachcianki i narodziny potomka.

    Kazdy tekst to trojka wskaznikow {polski, angielski, trzeci} (trzeci jezyk gra pokazuje tylko dla
    numeru jezyka 2, a ta wersja ma numer 0). Napisy lezą w kilku ciaglych obszarach (segmentach)
    pliku, wypelnionych w oryginale co do bajtu; miedzy nimi stoja napisy dziennika debugowania,
    do ktorych odwoluje sie kod, wiec obszarow nie wolno rozszerzac ani laczyc.

    Przy zapisie program uklada napisy od nowa. Uklad A (najpierw): kolejno wedlug miejsc, bez
    wspolnych tekstow - dla oryginalnych tekstow odtwarza oryginal co do bajtu. Gdy nowe teksty
    sie w nim nie mieszcza, uklad B: powtarzajace sie teksty tylko raz, kazdy w pierwszym
    segmencie, w ktorym jest miejsce. Czesc wskaznikow ma w tablicy relokacji 16-bitowy cel
    (LeFixups): ich tekst musi lezec ponizej 0x10000 obiektu danych."""
    kind = "queen_texts"
    LANG_COUNT = 3
    LIMIT16 = 0x10000      # wpisy relokacji z 16-bitowym celem: tekst musi zaczynac sie ponizej

    def __init__(self, key, title, groups, segments, text_delta, note="", details=""):
        self.key, self.title, self.note, self.details = key, title, note, details
        self.groups = [(k, t, list(offs)) for k, t, offs in groups]
        self.segments = [tuple(s) for s in segments]
        self.text_delta = text_delta

    @property
    def pool_size(self):
        return sum(end - start for start, end in self.segments)

    def group(self, key):
        for g in self.groups:
            if g[0] == key:
                return g
        raise KeyError(key)

    def slots(self, data):
        """Lista (klucz grupy, numer wpisu, numer jezyka, offset wskaznika w pliku, wskaznik, szeroki).

        `szeroki` = kazdy wpis relokacji tego wskaznika ma 32-bitowy cel."""
        fx = LeFixups(data)
        out = []
        for gkey, _title, offs in self.groups:
            for i, base in enumerate(offs):
                for k in range(self.LANG_COUNT):
                    at = base + 4 * k
                    ptr = struct.unpack_from("<I", data, at)[0]
                    recs = fx.find(data, at)
                    wide = bool(recs) and all(r["flags"] & LeFixups.FLAG_TARGET32 for r in recs)
                    out.append((gkey, i, k, at, ptr, wide))
        return out

    def _text_at(self, data, ptr):
        off = ptr + self.text_delta
        end = off
        while end < len(data) and data[end] != 0:
            end += 1
        return off, bytes(data[off:end])

    def check(self, data):
        for start, end in self.segments:
            if end > len(data):
                return f"0x{start:X}: obszar tekstów królowej wychodzi za koniec pliku"
        fx = LeFixups(data)
        if fx.error:
            return fx.error
        try:
            slots = self.slots(data)
        except (struct.error, IndexError) as e:
            return f"nie udało się odczytać wskaźników tekstów królowej: {e}"
        for gkey, i, k, at, ptr, _wide in slots:
            if ptr == 0:
                return f"0x{at:X}: tekst {k + 1} wpisu {i + 1} grupy „{gkey}” jest pusty (brak wskaźnika)"
            off, raw = self._text_at(data, ptr)
            if not any(s <= off and off + len(raw) + 1 <= e for s, e in self.segments):
                return (f"0x{at:X}: tekst {k + 1} wpisu {i + 1} grupy „{gkey}” leży pod "
                        f"0x{off:X}, poza obszarami tekstów królowej")
            recs = fx.find(data, at)
            if fx.error:
                return fx.error
            if not recs:
                return f"0x{at:X}: brak wpisu relokacji dla wskaźnika tekstu"
            for rec in recs:
                if rec["type"] != LeFixups.TYPE_OFFSET32 or rec["obj"] != 2 or rec["target"] != ptr:
                    return (f"0x{at:X}: wpis relokacji pod 0x{rec['at']:X} nie wygląda jak "
                            f"wskaźnik na ten tekst")
        for start, end in self.segments:
            used = fx.sources_in(data, start, end)
            if fx.error:
                return fx.error
            if used:
                return (f"0x{used[0]:X}: w obszarze tekstów królowej loader wpisuje adres "
                        f"(tekst zostałby nadpisany)")
        return None

    def read(self, data):
        """{klucz grupy: [[tekst polski, angielski, trzeci], ...]}"""
        out = {g[0]: [] for g in self.groups}
        for gkey, i, k, at, ptr, _wide in self.slots(data):
            row = out[gkey]
            if k == 0:
                row.append([])
            row[i].append(mazovia_decode(self._text_at(data, ptr)[1]))
        return out

    def _raws(self, data, texts, slots):
        """Bajty tekstu kazdego miejsca: z podanych tekstow, a gdy ich tam nie ma - z pliku."""
        out = []
        for gkey, i, k, at, ptr, _wide in slots:
            rows = texts.get(gkey) if texts else None
            if rows is not None and i < len(rows) and k < len(rows[i]):
                out.append(mazovia_encode(rows[i][k])[0])
            else:
                out.append(self._text_at(data, ptr)[1])
        return out

    def _layout_a(self, slots, raws):
        plan, seg, cur = [], 0, self.segments[0][0]
        for slot, raw in zip(slots, raws):
            need = len(raw) + 1
            while cur + need > self.segments[seg][1]:
                seg += 1
                if seg >= len(self.segments):
                    return None
                cur = self.segments[seg][0]
            if not slot[5] and cur - self.text_delta >= self.LIMIT16:
                return None
            plan.append((slot[3], raw, cur))
            cur += need
        return plan

    def _layout_b(self, slots, raws):
        narrow = {raw for slot, raw in zip(slots, raws) if not slot[5]}
        distinct = list(dict.fromkeys(raws))
        order = [r for r in distinct if r in narrow] + [r for r in distinct if r not in narrow]
        cursors = [s for s, _e in self.segments]
        where = {}
        for raw in order:
            for n, (_s, end) in enumerate(self.segments):
                cur = cursors[n]
                if cur + len(raw) + 1 > end:
                    continue
                if raw in narrow and cur - self.text_delta >= self.LIMIT16:
                    continue
                where[raw] = cur
                cursors[n] = cur + len(raw) + 1
                break
            else:
                return None
        return [(slot[3], raw, where[raw]) for slot, raw in zip(slots, raws)]

    def layout(self, data, texts):
        """[(offset wskaznika, bajty tekstu, offset tekstu w pliku)] dla podanych tekstow
        albo None, gdy sie nie mieszcza."""
        slots = self.slots(data)
        raws = self._raws(data, texts, slots)
        return self._layout_a(slots, raws) or self._layout_b(slots, raws)

    def used(self, data, texts):
        """Ile bajtow zajma teksty, gdy takie same sa zapisane tylko raz (uklad B)."""
        raws = self._raws(data, texts, self.slots(data))
        return sum(len(r) + 1 for r in dict.fromkeys(raws))

    def fits(self, data, texts):
        return self.layout(data, texts) is not None

    def write(self, data, texts):
        if self.read(data) == texts:
            return                                # nic nie zmieniono - nie ruszamy pliku
        plan = self.layout(data, texts)
        if plan is None:
            raise ValueError(f"Teksty królowej zajmują {self.used(data, texts)} B, a miejsca jest "
                             f"{self.pool_size} B (w kilku kawałkach pliku). Trzeba skrócić któryś "
                             f"tekst, np. angielski.")
        fx = LeFixups(data)
        if fx.error:
            raise ValueError(fx.error)
        for start, end in self.segments:
            data[start:end] = bytes(end - start)
        for at, raw, off in plan:
            data[off:off + len(raw)] = raw        # bajt zerowy jest juz na swoim miejscu
        for at, raw, off in plan:
            ptr = off - self.text_delta
            struct.pack_into("<I", data, at, ptr)
            for rec in fx.find(data, at):
                fx.write_target(data, rec, ptr)
