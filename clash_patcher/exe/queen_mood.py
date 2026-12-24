"""Krolowa: nastroj - kroki zmiany, progi potomka i odejscia, kara przy braku zlota (QueenMood).

Wszystkie te ustawienia siedza w arytmetyce nastroju w kodzie krolowej (plik 0xA47A4 w wersji DOS)
i dziela wspolne bajty: prog potomka H jest zapisany w sprawdzeniu potomka, w ograniczeniu nastroju po
zaplaconej zachciance i w ograniczeniu u komputera; prog odejscia L i dolna granica odmowy F (L albo
L + 1, "krolowa nigdy nie odchodzi") w kodzie odmowy. Dlatego to jedna funkcja `QueenMood` z wartoscia
slownikowa, a nie kilka niezaleznych liczb.

Kazde miejsce kodu ("site") ma kilka postaci (form) o tym samym rozmiarze: "orig" - oryginalne bajty
z wpisanym progiem/granica, "new" - przepisany kod z krokiem nastroju, "poor" - jak "new", ale bez
kary za odmowe, gdy gracza nie stac na zachcianke. Postac opisuje `ByteTemplate`: bajty hex, a {x} to
jeden bajt o nazwie x (h, l, f - progi, p, r, a - kroki). Odczyt rozpoznaje postac kazdego miejsca po
bajtach i sklada wartosc z powrotem; ustawienie wartosci oryginalnej daje oryginalne bajty.

Okno zachcianki zwraca w edx flage "przycisk Tak wylaczony" ([ebp-0x10]): robi to koncowka okna, w
miejscu 12 zbednych bajtow (zapis i ponowne wczytanie eax). Dwordy wpisow relokacji w kodzie nastroju
(0xA4D27, 0xA4D2D, 0xA4D5E, 0xA4D64, 0xA4DDC, 0xA4DE2) leza miedzy czesciami _a i _b i nowy kod
je omija skokami - zostaja bajt w bajt. Zrodlo asemblerowe: tools/build_queen_mood_patch.py.
"""
import re

_TOKEN = re.compile(r"\{(\w+)\}|([0-9a-fA-F]{2})")


class ByteTemplate:
    """Szablon bajtow: hex (spacje bez znaczenia), {x} = jeden bajt o nazwie x."""

    def __init__(self, text):
        compact = "".join(str(text).split())
        self.parts = []                        # bajt (int) albo nazwa (str)
        pos = 0
        while pos < len(compact):
            m = _TOKEN.match(compact, pos)
            if not m:
                raise ValueError(f"zly szablon bajtow: {text!r}")
            self.parts.append(m.group(1) if m.group(1) else int(m.group(2), 16))
            pos = m.end()
        names = []
        for p in self.parts:
            if isinstance(p, str) and p not in names:
                names.append(p)
        self.tokens = tuple(names)
        self.size = len(self.parts)

    def build(self, **values):
        return bytes((values[p] if isinstance(p, str) else p) & 0xFF for p in self.parts)

    def match(self, buf):
        """Slownik {nazwa: bajt}, gdy bajty pasuja do szablonu; None, gdy nie."""
        if len(buf) != self.size:
            return None
        found = {}
        for p, b in zip(self.parts, buf):
            if isinstance(p, str):
                if found.setdefault(p, b) != b:
                    return None
            elif p != b:
                return None
        return found


class QueenMood:
    """Nastroj krolowej: kroki zmiany, progi potomka i odejscia, kara przy braku zlota.

    Wartosc: {"pay": krok po zaplaconej zachciance, "refuse": krok po odmowie, "poor_free": odmowa
    bez kary, gdy gracza nie stac, "ai_step": krok nastroju krolowej komputera, "heir": nastroj, przy
    ktorym rodzi sie potomek (2..9), "leave": nastroj, przy ktorym odchodzi (1..heir-1),
    "never_leave": odmowa nigdy nie obniza nastroju do progu odejscia}. Nastroj zostaje w 1..9, wiec
    tablica 10 opisow nastroju w oknie dworu pozostaje poprawna.

    sites: slownik nazwa -> (offset, {postac: szablon_hex}); wszystkie postacie miejsca maja ten sam
    rozmiar."""
    kind = "queen_mood"
    ORIGINAL = {"pay": 1, "refuse": 1, "poor_free": False, "ai_step": 1,
                "heir": 9, "leave": 1, "never_leave": False}
    STEP_MIN, STEP_MAX = 0, 8
    HEIR_MIN, HEIR_MAX = 2, 9
    LEAVE_MIN = 1

    def __init__(self, key, title, sites, note="", details=""):
        self.key, self.title, self.note, self.details = key, title, note, details
        self.sites = {}
        for name, (offset, forms) in sites.items():
            built = {form: ByteTemplate(tpl) for form, tpl in forms.items()}
            if len({t.size for t in built.values()}) != 1:
                raise ValueError(f"postacie miejsca {name} maja rozne rozmiary")
            self.sites[name] = (offset, built)

    def _clamp(self, value):
        """Wartosc w dozwolonych zakresach (brakujace klucze z ORIGINAL)."""
        o = self.ORIGINAL
        v = value if isinstance(value, dict) else {}

        def num(k, lo, hi):
            try:
                n = int(v.get(k, o[k]))
            except (TypeError, ValueError):
                n = o[k]
            return max(lo, min(hi, n))

        heir = num("heir", self.HEIR_MIN, self.HEIR_MAX)
        return {"pay": num("pay", self.STEP_MIN, self.STEP_MAX),
                "refuse": num("refuse", self.STEP_MIN, self.STEP_MAX),
                "poor_free": bool(v.get("poor_free", o["poor_free"])),
                "ai_step": num("ai_step", self.STEP_MIN, self.STEP_MAX),
                "heir": heir,
                "leave": num("leave", self.LEAVE_MIN, heir - 1),
                "never_leave": bool(v.get("never_leave", o["never_leave"]))}

    def layout(self, value):
        """{offset: bajty} dla kazdego miejsca; wartosc najpierw obcinana do zakresow."""
        v = self._clamp(value)
        h, l = v["heir"], v["leave"]
        f = l + 1 if v["never_leave"] else l
        tok = {"h": h, "l": l, "f": f, "p": v["pay"], "r": v["refuse"], "a": v["ai_step"]}
        poor = v["poor_free"]
        pay_orig = v["pay"] == 1 and not poor
        form = {"heir": "orig", "leave": "orig",
                "decision": "poor" if poor else "orig", "tail": "poor" if poor else "orig",
                "pay_a": "orig" if pay_orig else "new",
                "pay_b": "orig" if pay_orig else ("poor" if poor else "new"),
                "refuse_a": "orig" if v["refuse"] == 1 else "new",
                "refuse_b": "orig" if v["refuse"] == 1 else "new",
                "ai_a": "orig" if v["ai_step"] == 1 else "new",
                "ai_b": "orig" if v["ai_step"] == 1 else "new"}
        return {self.sites[name][0]: self.sites[name][1][form[name]].build(**tok)
                for name in self.sites}

    def _parse(self, data):
        """(wartosc, None) albo (None, komunikat o bledzie)."""
        found, forms, tokens = {}, {}, {}
        for name, (offset, tpls) in self.sites.items():
            size = next(iter(tpls.values())).size
            buf = bytes(data[offset:offset + size])
            for form, tpl in tpls.items():
                m = tpl.match(buf)
                if m is not None:
                    found[name], forms[name] = m, form
                    break
            else:
                return None, (f"0x{offset:X}: kod nastroju królowej nie wygląda ani jak oryginał, "
                              f"ani jak znana zmiana")
            for t, b in found[name].items():
                if tokens.setdefault(t, b) != b:
                    return None, "ustawienia nastroju królowej w kodzie są niespójne"
        bad = "ustawienia nastroju królowej w kodzie są niespójne"
        if (forms["pay_a"], forms["pay_b"]) not in (("orig", "orig"), ("new", "new"), ("new", "poor")):
            return None, bad
        poor = forms["decision"] == "poor"
        if (forms["tail"] == "poor") != poor or (forms["pay_b"] == "poor") != poor:
            return None, bad
        if poor and forms["pay_a"] != "new":
            return None, bad
        if forms["refuse_a"] != forms["refuse_b"] or forms["ai_a"] != forms["ai_b"]:
            return None, bad
        h, l, f = tokens["h"], tokens["l"], tokens["f"]
        p = tokens["p"] if forms["pay_a"] == "new" else 1
        r = tokens["r"] if forms["refuse_a"] == "new" else 1
        a = tokens["a"] if forms["ai_a"] == "new" else 1
        if not (self.HEIR_MIN <= h <= self.HEIR_MAX and self.LEAVE_MIN <= l < h and f in (l, l + 1)):
            return None, bad
        if not all(self.STEP_MIN <= x <= self.STEP_MAX for x in (p, r, a)):
            return None, bad
        return {"pay": p, "refuse": r, "poor_free": poor, "ai_step": a,
                "heir": h, "leave": l, "never_leave": f == l + 1}, None

    def check(self, data):
        return self._parse(data)[1]

    def read(self, data):
        value, err = self._parse(data)
        if err:
            raise ValueError(err)
        return value

    def write(self, data, value):
        for offset, buf in self.layout(value).items():
            data[offset:offset + len(buf)] = buf
