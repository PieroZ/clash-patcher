"""Poprawki bledow gry: podmiana fragmentu kodu, wlaczana jednym przelacznikiem.

Kazde miejsce to (offset, oryginalne bajty, nowe bajty); program rozpoznaje oba stany,
wiec umie tez wrocic do oryginalu. Same bajty poprawek leza w profilu wersji gry.
"""


class CodePatch:
    """Poprawka kodu wlaczana/wylaczana jednym przelacznikiem.

    sites: lista (offset, oryginalne_bajty_hex | None, nowe_bajty_hex).
    None = w oryginale same zera (wolne miejsce na koncu sekcji kodu, gdzie trafia nowy kod).
    Kazde miejsce musi miec albo oryginalne, albo nowe bajty - wszystkie w tym samym stanie."""
    kind = "codepatch"

    def __init__(self, key, title, sites, description="", note="", details=""):
        self.key, self.title, self.description, self.note = key, title, description, note
        self.details = details
        self.sites = []
        for off, orig, new in sites:
            new = bytes.fromhex(new)
            orig = bytes(len(new)) if orig is None else bytes.fromhex(orig)
            assert len(orig) == len(new), hex(off)
            self.sites.append((off, orig, new))

    def _states(self, data):
        out = []
        for off, orig, new in self.sites:
            cur = bytes(data[off:off + len(orig)])
            out.append("orig" if cur == orig else "new" if cur == new else None)
        return out

    def check(self, data):
        st = self._states(data)
        if None in st:
            return f"0x{self.sites[st.index(None)][0]:X}: bajty nie wyglądają ani jak oryginał, ani jak poprawka"
        if len(set(st)) > 1:
            return "poprawka jest wgrana tylko częściowo"
        return None

    def read(self, data):
        return self._states(data)[0] == "new"

    def write(self, data, on):
        for off, orig, new in self.sites:
            data[off:off + len(orig)] = new if on else orig


class EntrenchBonus:
    """Premia do obrony za okopanie (bit 1 bajtu +0x16 jednostki).

    Oryginal: obrona = obrona * 320 / 256 (x1,25 w dol) -> 1-3: +0, 4-7: +1, 8-11: +2, 12-15: +3.
    Wariant:  obrona = obrona + N - w miejscu mnozenia wpisujemy 'add ..., N' i skok za stary kod.
    sites: lista (offset, oryginalne_bajty_hex, szablon_hex z 'NN' w miejscu N)."""
    kind = "entrench"

    def __init__(self, key, title, sites, note=""):
        self.key, self.title, self.note = key, title, note
        self.sites = [(off, bytes.fromhex(orig), tpl) for off, orig, tpl in sites]

    @staticmethod
    def _build(tpl, n):
        return bytes.fromhex(tpl.replace("NN", f"{n & 0xFF:02X}"))

    def _site_state(self, data, off, orig, tpl):
        cur = bytes(data[off:off + len(orig)])
        if cur == orig:
            return ("orig", None)
        probe = self._build(tpl, 0)
        nn = tpl.replace(" ", "").index("NN") // 2
        if cur[:nn] == probe[:nn] and cur[nn + 1:len(probe)] == probe[nn + 1:]:
            return ("fixed", cur[nn])
        return None

    def check(self, data):
        states = [self._site_state(data, *s) for s in self.sites]
        if any(s is None for s in states):
            bad = self.sites[states.index(None)][0]
            return f"0x{bad:X}: kod nie wygląda ani jak oryginał, ani jak znana poprawka"
        if len(set(states)) > 1:
            return "miejsca liczenia okopania mają różne ustawienia"
        return None

    def read(self, data):
        mode, n = self._site_state(data, *self.sites[0])
        return {"mode": mode, "n": n if n is not None else 1}

    def write(self, data, val):
        for off, orig, tpl in self.sites:
            if val["mode"] == "orig":
                data[off:off + len(orig)] = orig
            else:
                patch = self._build(tpl, max(0, min(15, val["n"])))
                data[off:off + len(orig)] = orig          # najpierw czysty stan
                data[off:off + len(patch)] = patch

    @staticmethod
    def bonus(defense, val):
        if val["mode"] == "orig":
            return defense * 320 // 256 - defense
        return val["n"]
