"""Ramki z liczbami zakladki "Krolowa": zachcianki, nastroj i potomkowie, krolowa komputera, odejscie.

Kazda ramka edytuje kilka znalezisk naraz. Nastroj (`queen_mood`) jest jednym znaleziskiem o wartosci
slownikowej, wiec jego pola rozdzielaja sie miedzy ramki (MOOD_FIELDS); zakladka sklada je z powrotem.
Ramki nie zapisuja nic do pliku - robi to dopiero `QueenTab.store`.
"""
from html import escape
from math import ceil

from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QGroupBox, QHBoxLayout, QLabel, QSpinBox, QVBoxLayout)

from clash_patcher import exe as cp
from clash_patcher import manual
from clash_patcher.plural import turns_word
from clash_patcher.ui.info_window import paras, pin_info
from clash_patcher.ui.qt_helpers import note_label, pct

_RED = "color: #c0392b;"
_ORIG_INTERVAL = cp.QueenInterval.ORIGINAL
_MOOD = cp.QueenMood


class QueenBox(QGroupBox):
    """Podstawa ramek: pola przypisane do znalezisk, notka "Niedostepne", ikona "i", ochrona
    przed zapisem podczas wczytywania."""
    KEYS = ()
    MOOD_FIELDS = ()
    # klucz znaleziska -> notka z okna "i" (gdy ma byc inna niz ft.note)
    PART_NOTES = {}
    TITLE = ""

    def __init__(self, exe, on_change):
        super().__init__(self.TITLE)
        self.on_change = on_change
        self._loading = False
        self._built = False
        self._features = exe.features
        self._problems = exe.problems
        self._controls = {key: [] for key in self.KEYS}
        self._turn_spins = []
        self.lay = QVBoxLayout(self)
        self.preview = QLabel("")
        self.preview.setWordWrap(True)
        self.error = QLabel("")
        self.error.setWordWrap(True)
        self.error.setStyleSheet(_RED)
        self.error.setVisible(False)

    # --- budowanie ---

    def _ft(self, key):
        return self._features.get(key)

    def _reg(self, key, widget):
        self._controls[key].append(widget)
        return widget

    def _spin(self, key, name, lo, hi, tip=""):
        spin = self._reg(key, QSpinBox())
        spin.setObjectName(name)
        spin.setRange(lo, hi)
        spin.setMinimumWidth(130)
        if tip:
            spin.setToolTip(tip)
        spin.valueChanged.connect(self._changed)
        return spin

    def _check(self, key, name, text, tip=""):
        box = self._reg(key, QCheckBox(text))
        box.setObjectName(name)
        if tip:
            box.setToolTip(tip)
        box.toggled.connect(self._changed)
        return box

    def _row(self, text, *widgets):
        row = QHBoxLayout()
        row.addWidget(QLabel(text))
        for w in widgets:
            row.addWidget(w)
        row.addStretch(1)
        self.lay.addLayout(row)
        return row

    def _interval(self, key, text, default_lo):
        """Dwa pola 'od ... do ...' liczby tur dla znaleziska QueenInterval."""
        ft = self._ft(key)
        lo, hi = (ft.lo, ft.hi) if ft else (default_lo, 255)
        mn = self._spin(key, key + "_min", lo, hi,
                        f"offset 0x{ft.min_instr.value_offset:X}" if ft else "")
        mx = self._spin(key, key + "_max", lo, hi,
                        f"offset 0x{ft.max_instr.value_offset:X}" if ft else "")
        mn.setValue(_ORIG_INTERVAL["min"])
        mx.setValue(_ORIG_INTERVAL["max"])
        self._turn_spins += [mn, mx]
        row = self._row(text, QLabel("od"), mn, QLabel("do"), mx)
        return mn, mx, row

    def _finish(self):
        """Na koncu konstruktora: podglad, notki o brakach, ikona i."""
        self.lay.addWidget(self.preview)
        self.lay.addWidget(self.error)
        for key in self.KEYS:
            if self._ft(key) is None:
                for w in self._controls[key]:
                    w.setEnabled(False)
                self.lay.addWidget(note_label(
                    "Niedostępne: " + self._problems.get(key, "brak w tej wersji gry")))
        html = ""
        for key in self.KEYS:
            ft = self._ft(key)
            if ft is None:
                continue
            note = self.PART_NOTES.get(key, ft.note)
            html += f"<p><b>{escape(ft.title)}</b></p>" + paras(note) + manual.feature_details(ft)
        pin_info(self, self.title(), html)
        self._built = True
        self._update_suffixes()
        self._update_preview(self._ctx_from(self.values()))

    # --- wartosci ---

    def _changed(self, *_):
        if not self._built:
            return
        self._update_suffixes()
        self._update_preview(self._ctx_from(self.values()))
        if not self._loading:
            self.on_change()

    def _update_suffixes(self):
        for spin in self._turn_spins:
            spin.setSuffix(" " + turns_word(spin.value()))

    def _ctx_from(self, vals):
        ctx = dict(vals)
        mood = dict(_MOOD.ORIGINAL)
        mood.update(vals.get("queen_mood", {}))
        ctx["queen_mood"] = mood
        return ctx

    def load(self, values):
        self._loading = True
        try:
            self._load(values)
        finally:
            self._loading = False
        self._update_suffixes()
        self._update_preview(self._ctx_from(self.values()))

    def _load(self, values):
        raise NotImplementedError

    def values(self):
        raise NotImplementedError

    def _update_preview(self, ctx):
        raise NotImplementedError

    def _check_ctx(self, ctx):
        """Tekst bledu albo '' - dla refresh."""
        return ""

    def refresh(self, ctx):
        mood = dict(_MOOD.ORIGINAL)
        mood.update(ctx.get("queen_mood", {}))
        ctx = dict(ctx, queen_mood=mood)
        self._update_preview(ctx)
        text = self._check_ctx(ctx)
        self.error.setText(text)
        self.error.setVisible(bool(text))
        return not text

    def _has(self, key):
        return self._ft(key) is not None


def _interval_text(iv, what):
    a, b = iv["min"], iv["max"]
    orig = f"{_ORIG_INTERVAL['min']}–{_ORIG_INTERVAL['max']}"
    span = f"{a}" if a == b else f"{a}–{b}"
    return f"{what} co {span} {turns_word(b)} (w oryginale {orig})"


def _interval_error(iv, label):
    if iv["min"] > iv["max"]:
        return f"{label}: najmniejszy odstęp ({iv['min']}) jest większy od największego ({iv['max']})."
    return ""


class WhimRulesBox(QueenBox):
    """Zachcianki: jak czesto krolowa prosi i co zmienia zaplata albo odmowa."""
    TITLE = "Zachcianki: jak często i co zmieniają"
    KEYS = ("queen_interval_whim", "queen_interval_wedding", "queen_mood")
    MOOD_FIELDS = ("pay", "refuse", "poor_free")
    PART_NOTES = {"queen_mood": manual.NOTE_QUEEN_MOOD_WHIMS}

    def __init__(self, exe, on_change):
        super().__init__(exe, on_change)
        self.whim_min, self.whim_max, _ = self._interval(
            "queen_interval_whim", "Kolejna prośba po:", 2)
        self.wedding_min, self.wedding_max, row = self._interval(
            "queen_interval_wedding", "Pierwsza prośba po ślubie:", 1)
        row.insertWidget(row.count() - 1, QLabel("(u komputera: pierwszy wzrost nastroju)"))
        step_tip = "Offsety: w oknie „i” tej ramki."
        self.pay = self._spin("queen_mood", "queen_mood_pay", _MOOD.STEP_MIN, _MOOD.STEP_MAX, step_tip)
        self.refuse = self._spin("queen_mood", "queen_mood_refuse", _MOOD.STEP_MIN, _MOOD.STEP_MAX,
                                 step_tip)
        self.pay.setValue(_MOOD.ORIGINAL["pay"])
        self.refuse.setValue(_MOOD.ORIGINAL["refuse"])
        self._row("Zapłacona zachcianka podnosi nastrój o:", self.pay)
        self._row("Odmowa obniża nastrój o:", self.refuse)
        self.poor_free = self._check(
            "queen_mood", "queen_mood_poor_free",
            "Odmowa nie obniża nastroju, gdy gracza nie stać na zachciankę")
        self.lay.addWidget(self.poor_free)
        self._finish()

    def _load(self, values):
        if self._has("queen_interval_whim"):
            iv = values["queen_interval_whim"]
            self.whim_min.setValue(iv["min"])
            self.whim_max.setValue(iv["max"])
        if self._has("queen_interval_wedding"):
            iv = values["queen_interval_wedding"]
            self.wedding_min.setValue(iv["min"])
            self.wedding_max.setValue(iv["max"])
        if self._has("queen_mood"):
            m = values["queen_mood"]
            self.pay.setValue(m["pay"])
            self.refuse.setValue(m["refuse"])
            self.poor_free.setChecked(bool(m["poor_free"]))

    def values(self):
        out = {}
        if self._has("queen_interval_whim"):
            out["queen_interval_whim"] = {"min": self.whim_min.value(), "max": self.whim_max.value()}
        if self._has("queen_interval_wedding"):
            out["queen_interval_wedding"] = {"min": self.wedding_min.value(),
                                             "max": self.wedding_max.value()}
        if self._has("queen_mood"):
            out["queen_mood"] = {"pay": self.pay.value(), "refuse": self.refuse.value(),
                                 "poor_free": self.poor_free.isChecked()}
        return out

    def _update_preview(self, ctx):
        o = _MOOD.ORIGINAL
        m = ctx["queen_mood"]
        lines = []
        if "queen_interval_whim" in ctx:
            lines.append(_interval_text(ctx["queen_interval_whim"], "Królowa prosi o prezent") + ".")
        if "queen_interval_wedding" in ctx:
            lines.append(_interval_text(ctx["queen_interval_wedding"],
                                        "Pierwsza prośba po ślubie pojawia się") + ". Ten odstęp "
                         "dotyczy też komputera: tyle tur do pierwszego wzrostu nastroju jego królowej.")
        if self._has("queen_mood"):
            lines.append(f"Zapłata: nastrój +{m['pay']} (w oryginale +{o['pay']}), odmowa: "
                         f"−{m['refuse']} (w oryginale −{o['refuse']}).")
            lines.append("Gdy gracza nie stać na prezent, odmowa nie kosztuje nastroju."
                         if m["poor_free"] else
                         "Gdy gracza nie stać na prezent, musi odmówić i traci nastrój jak przy "
                         "każdej odmowie.")
        self.preview.setText(" ".join(lines))

    def _check_ctx(self, ctx):
        for key, label in (("queen_interval_whim", "Kolejna prośba"),
                           ("queen_interval_wedding", "Pierwsza prośba po ślubie")):
            if key in ctx:
                err = _interval_error(ctx[key], label)
                if err:
                    return err
        return ""


class MoodBox(QueenBox):
    """Nastroj poczatkowy, prog potomka i podzial na syna i corke."""
    TITLE = "Nastrój królowej i potomkowie"
    KEYS = ("queen_mood_wedding", "queen_mood_heir", "queen_heir_sex", "queen_mood")
    MOOD_FIELDS = ("heir",)
    PART_NOTES = {"queen_mood": manual.NOTE_QUEEN_MOOD_THRESHOLD}

    def __init__(self, exe, on_change):
        super().__init__(exe, on_change)
        wed, heir = self._ft("queen_mood_wedding"), self._ft("queen_mood_heir")
        sex = self._ft("queen_heir_sex")
        self.wedding = self._spin(
            "queen_mood_wedding", "queen_mood_wedding", wed.lo if wed else 1, wed.hi if wed else 9,
            f"offset 0x{wed.instr.value_offset:X}" if wed else "")
        self.after_heir = self._spin(
            "queen_mood_heir", "queen_mood_heir", heir.lo if heir else 1, heir.hi if heir else 9,
            f"offset 0x{heir.instr.value_offset:X}" if heir else "")
        self.threshold = self._spin("queen_mood", "queen_mood_heir_threshold",
                                    _MOOD.HEIR_MIN, _MOOD.HEIR_MAX)
        self.sex = self._spin(
            "queen_heir_sex", "queen_heir_sex", cp.QueenHeirSex.MIN, cp.QueenHeirSex.MAX,
            f"offset 0x{sex.value_offset:X}, 0x{sex.opcode_offset:X}" if sex else "")
        self.sex.setSuffix(" na 101")
        self.wedding.setValue(5)
        self.after_heir.setValue(5)
        self.threshold.setValue(_MOOD.ORIGINAL["heir"])
        self.sex.setValue(cp.QueenHeirSex.ORIGINAL)
        self._row("Nastrój po ślubie:", self.wedding, QLabel("(także komputer)"))
        self._row("Nastrój po narodzinach potomka:", self.after_heir, QLabel("(także komputer)"))
        self._row("Potomek rodzi się przy nastroju:", self.threshold, QLabel("(także komputer)"))
        self._row("Szansa na córkę (wyniki losowania 0–100):", self.sex)
        self._finish()

    def _load(self, values):
        if self._has("queen_mood_wedding"):
            self.wedding.setValue(values["queen_mood_wedding"])
        if self._has("queen_mood_heir"):
            self.after_heir.setValue(values["queen_mood_heir"])
        if self._has("queen_mood"):
            self.threshold.setValue(values["queen_mood"]["heir"])
        if self._has("queen_heir_sex"):
            self.sex.setValue(values["queen_heir_sex"])

    def values(self):
        out = {}
        if self._has("queen_mood_wedding"):
            out["queen_mood_wedding"] = self.wedding.value()
        if self._has("queen_mood_heir"):
            out["queen_mood_heir"] = self.after_heir.value()
        if self._has("queen_heir_sex"):
            out["queen_heir_sex"] = self.sex.value()
        if self._has("queen_mood"):
            out["queen_mood"] = {"heir": self.threshold.value()}
        return out

    def _update_preview(self, ctx):
        m = ctx["queen_mood"]
        lines = []
        if self._has("queen_mood"):
            lines.append(f"Potomek rodzi się, gdy nastrój królowej dojdzie do {m['heir']} "
                         f"(w oryginale {_MOOD.ORIGINAL['heir']}). Dotyczy też komputera.")
        if "queen_mood_wedding" in ctx:
            lines.append(f"Po ślubie nastrój wynosi {ctx['queen_mood_wedding']} "
                         "(w oryginale 5).")
        if "queen_mood_heir" in ctx:
            lines.append(f"Po narodzinach potomka wraca do {ctx['queen_mood_heir']} "
                         "(w oryginale 5).")
        if "queen_heir_sex" in ctx:
            d = ctx["queen_heir_sex"]
            total = cp.QueenHeirSex.OUTCOMES
            lines.append(f"Córka: {d} z {total} wyników losowania, czyli ok. {pct(d, total)} "
                         f"(syn: {total - d}, ok. {pct(total - d, total)}). W oryginale 51 z 101.")
        self.preview.setText(" ".join(lines))

    def _check_ctx(self, ctx):
        m = ctx["queen_mood"]
        lo, hi = m["leave"] + 1, m["heir"]
        for key, label in (("queen_mood_wedding", "Nastrój po ślubie"),
                           ("queen_mood_heir", "Nastrój po narodzinach potomka")):
            if key in ctx and not lo <= ctx[key] <= hi:
                return (f"{label} ({ctx[key]}) musi mieścić się między progiem odejścia "
                        f"plus 1 ({lo}) a progiem potomka ({hi}).")
        if m["leave"] >= m["heir"]:
            return (f"Próg odejścia ({m['leave']}) musi być mniejszy od progu potomka "
                    f"({m['heir']}).")
        return ""


class AiQueenBox(QueenBox):
    """Krolowa komputera: tempo wzrostu nastroju."""
    TITLE = "Królowa komputera"
    KEYS = ("queen_interval_ai", "queen_mood")
    MOOD_FIELDS = ("ai_step",)
    PART_NOTES = {"queen_mood": manual.NOTE_QUEEN_MOOD_AI}

    def __init__(self, exe, on_change):
        super().__init__(exe, on_change)
        self.step = self._spin("queen_mood", "queen_mood_ai_step", _MOOD.STEP_MIN, _MOOD.STEP_MAX)
        self.step.setValue(_MOOD.ORIGINAL["ai_step"])
        self.ai_min, self.ai_max, _ = self._interval(
            "queen_interval_ai", "Nastrój rośnie co:", 1)
        self._row("Nastrój królowej komputera rośnie o:", self.step)
        self._finish()

    def _load(self, values):
        if self._has("queen_mood"):
            self.step.setValue(values["queen_mood"]["ai_step"])
        if self._has("queen_interval_ai"):
            iv = values["queen_interval_ai"]
            self.ai_min.setValue(iv["min"])
            self.ai_max.setValue(iv["max"])

    def values(self):
        out = {}
        if self._has("queen_interval_ai"):
            out["queen_interval_ai"] = {"min": self.ai_min.value(), "max": self.ai_max.value()}
        if self._has("queen_mood"):
            out["queen_mood"] = {"ai_step": self.step.value()}
        return out

    def _update_preview(self, ctx):
        m = ctx["queen_mood"]
        lines = []
        if "queen_interval_ai" in ctx:
            lines.append(_interval_text(ctx["queen_interval_ai"], "Nastrój królowej komputera rośnie")
                         + ".")
        if self._has("queen_mood"):
            k, h = m["ai_step"], m["heir"]
            s2 = ctx.get("queen_mood_heir", 5)
            if k == 0:
                lines.append("Nastrój nie rośnie, więc komputer nie ma potomków.")
            else:
                iv = ctx.get("queen_interval_ai", _ORIG_INTERVAL)
                turns = ceil(max(h - s2, 0) / k) * (iv["min"] + iv["max"]) / 2 + 1
                lines.append(f"Krok +{k} (w oryginale +{_MOOD.ORIGINAL['ai_step']}): potomek "
                             f"średnio co ok. {turns:.0f} {turns_word(round(turns))}.")
        self.preview.setText(" ".join(lines))

    def _check_ctx(self, ctx):
        return _interval_error(ctx["queen_interval_ai"], "Wzrost nastroju komputera") \
            if "queen_interval_ai" in ctx else ""


class FlightBox(QueenBox):
    """Odejscie krolowej: prog, zemsta i dlugosc zarazy."""
    TITLE = "Odejście królowej"
    KEYS = ("queen_flight", "queen_plague", "queen_mood")
    MOOD_FIELDS = ("leave", "never_leave")
    PART_NOTES = {"queen_mood": manual.NOTE_QUEEN_MOOD_LEAVE}

    def __init__(self, exe, on_change):
        super().__init__(exe, on_change)
        plague = self._ft("queen_plague")
        self.leave = self._spin("queen_mood", "queen_mood_leave", _MOOD.LEAVE_MIN, 8)
        self.leave.setValue(_MOOD.ORIGINAL["leave"])
        self.never = self._check("queen_mood", "queen_mood_never_leave",
                                 "Królowa nigdy nie odchodzi (odmowa nie obniża nastroju do progu)")
        self.plague = self._spin(
            "queen_plague", "queen_plague", plague.lo if plague else 1, plague.hi if plague else 7,
            f"offset 0x{plague.instr.value_offset:X}" if plague else "")
        self.plague.setValue(5)
        self._turn_spins.append(self.plague)
        self._row("Królowa odchodzi przy nastroju:", self.leave)
        self.lay.addWidget(self.never)
        self.combos = []
        flight = self._ft("queen_flight")
        for k in range(4):
            combo = self._reg("queen_flight", QComboBox())
            combo.setObjectName(f"queen_flight_{k}")
            for o, label in enumerate(manual.QUEEN_FLIGHT_OUTCOMES):
                combo.addItem(label, o)
            if flight:
                combo.setToolTip(f"offset 0x{flight.slot_offset(k):X}")
            combo.currentIndexChanged.connect(self._changed)
            self.combos.append(combo)
            self._row(f"Zemsta przy losowaniu {k + 1} z 4 (po 25%):", combo)
            combo.setCurrentIndex(k)
        self._row("Długość zarazy:", self.plague)
        self._finish()

    def _load(self, values):
        if self._has("queen_mood"):
            m = values["queen_mood"]
            self.leave.setValue(m["leave"])
            self.never.setChecked(bool(m["never_leave"]))
        if self._has("queen_flight"):
            for combo, o in zip(self.combos, values["queen_flight"]):
                combo.setCurrentIndex(combo.findData(o))
        if self._has("queen_plague"):
            self.plague.setValue(values["queen_plague"])

    def values(self):
        out = {}
        if self._has("queen_flight"):
            out["queen_flight"] = [c.currentData() for c in self.combos]
        if self._has("queen_plague"):
            out["queen_plague"] = self.plague.value()
        if self._has("queen_mood"):
            out["queen_mood"] = {"leave": self.leave.value(), "never_leave": self.never.isChecked()}
        return out

    def _update_preview(self, ctx):
        lines = []
        if self._has("queen_mood"):
            m = ctx["queen_mood"]
            lines.append(f"Królowa odchodzi, gdy nastrój spadnie do {m['leave']} "
                         f"(w oryginale {_MOOD.ORIGINAL['leave']}).")
            if m["never_leave"]:
                lines.append("Odmowa nigdy nie obniża nastroju do progu odejścia, więc królowa "
                             "nie odchodzi z powodu odmów.")
        if "queen_flight" in ctx:
            counts = [0] * 4
            for o in ctx["queen_flight"]:
                counts[o] += 1
            parts = [f"{label.lower()}: {25 * n}%" for label, n in
                     zip(manual.QUEEN_FLIGHT_OUTCOMES, counts) if n]
            lines.append("Szanse: " + "; ".join(parts) + ".")
        if "queen_plague" in ctx:
            n = ctx["queen_plague"]
            lines.append(f"Zaraza trwa {n} {turns_word(n)} (w oryginale 5).")
        self.preview.setText(" ".join(lines))

    def _check_ctx(self, ctx):
        m = ctx["queen_mood"]
        if m["leave"] >= m["heir"]:
            return (f"Próg odejścia ({m['leave']}) musi być mniejszy od progu potomka "
                    f"({m['heir']}).")
        return ""
