"""Zakladka "Krolowa": kiedy przychodzi posel z propozycja malzenstwa, czy wraca po odmowie,
a do tego zachcianki, nastroj, potomkowie, krolowa komputera, odejscie i teksty krolowej."""
from PySide6.QtWidgets import QCheckBox, QGroupBox, QHBoxLayout, QLabel, QSpinBox, QVBoxLayout

from clash_patcher import exe as cp
from clash_patcher import manual
from clash_patcher.plural import turns_word
from clash_patcher.ui.info_window import info_row, paras, pin_feature_info
from clash_patcher.ui.queen.boxes import AiQueenBox, FlightBox, MoodBox, WhimRulesBox
from clash_patcher.ui.queen.texts import QueenTextsBox, QueenTextState, QueenWhimsBox
from clash_patcher.ui.qt_helpers import note_label
from clash_patcher.ui.tabs.base import Tab


class QueenTab(Tab):
    """Krolowa: prog sily krolestwa dla posla i powrot posla po odmowie."""
    TITLE = "Królowa"

    def __init__(self, exe, on_change):
        super().__init__()
        self.on_change = on_change
        self._loading = False
        self.strength_ft = exe.features.get("queen_strength")
        self.retry_ft = exe.features.get("queen_retry")
        lay = QVBoxLayout(self)
        lay.addLayout(info_row("Królowa", paras(*manual.INTRO_QUEEN), label="Opis"))

        box = QGroupBox(self.strength_ft.title if self.strength_ft else manual.TITLE_QUEEN_STRENGTH)
        bl = QVBoxLayout(box)
        row = QHBoxLayout()
        row.addWidget(QLabel("Siła królestwa co najmniej:"))
        self.strength = QSpinBox()
        self.strength.setRange(cp.QueenStrength.MIN, cp.QueenStrength.MAX)
        self.strength.setSingleStep(100)
        self.strength.setMinimumWidth(130)
        self.strength.setValue(cp.QueenStrength.ORIGINAL)
        row.addWidget(self.strength)
        row.addStretch(1)
        bl.addLayout(row)
        self.strength_preview = QLabel("")
        self.strength_preview.setWordWrap(True)
        bl.addWidget(self.strength_preview)
        lay.addWidget(box)
        if self.strength_ft:
            pin_feature_info(box, self.strength_ft)
            self.strength.setToolTip(f"offset 0x{self.strength_ft.instr.value_offset:X}")
            self.strength.valueChanged.connect(self._changed)
        else:
            box.setEnabled(False)
            lay.addWidget(note_label(
                "Niedostępne: " + exe.problems.get("queen_strength", "brak w tej wersji gry")))

        box = QGroupBox(self.retry_ft.title if self.retry_ft else manual.TITLE_QUEEN_RETRY)
        bl = QVBoxLayout(box)
        self.retry_on = QCheckBox("Włączone")
        bl.addWidget(self.retry_on)
        row = QHBoxLayout()
        row.addWidget(QLabel("Odstęp między propozycjami:"))
        self.turns = QSpinBox()
        self.turns.setRange(cp.QueenRetry.MIN_TURNS, cp.QueenRetry.MAX_TURNS)
        self.turns.setMinimumWidth(130)
        self.turns.setValue(cp.QueenRetry.DEFAULT_TURNS)
        row.addWidget(self.turns)
        row.addStretch(1)
        bl.addLayout(row)
        self.retry_preview = QLabel("")
        self.retry_preview.setWordWrap(True)
        bl.addWidget(self.retry_preview)
        lay.addWidget(box)
        if self.retry_ft:
            pin_feature_info(box, self.retry_ft)
            one = self.retry_ft.single[0] + len(self.retry_ft.single[1]) - 1
            self.turns.setToolTip(f"offset 0x{self.retry_ft.turns_offset:X} "
                                  f"(przy 1 turze: jeden bajt pod 0x{one:X})")
            self.retry_on.toggled.connect(self._changed)
            self.turns.valueChanged.connect(self._changed)
        else:
            box.setEnabled(False)
            lay.addWidget(note_label(
                "Niedostępne: " + exe.problems.get("queen_retry", "brak w tej wersji gry")))
        # nowe ramki: wspolny stan tekstow dla tabeli zachcianek i ramki tekstow
        self.loaded = {}
        state = QueenTextState(exe)
        self.boxes = [QueenWhimsBox(exe, self._box_changed, state),
                      WhimRulesBox(exe, self._box_changed),
                      MoodBox(exe, self._box_changed),
                      AiQueenBox(exe, self._box_changed),
                      FlightBox(exe, self._box_changed),
                      QueenTextsBox(exe, self._box_changed, state)]
        for b in self.boxes:
            lay.addWidget(b)
        lay.addStretch(1)
        self._update()
        self._refresh()

    def _update(self):
        n = self.strength.value()
        text = (f"Poseł przychodzi na początku pierwszej tury, w której siła królestwa gracza "
                f"wynosi co najmniej {n} (w oryginale {cp.QueenStrength.ORIGINAL}).")
        if n == 0:
            text += " Przy 0 przychodzi już w pierwszej turze gry."
        self.strength_preview.setText(text)
        t = self.turns.value()
        on = self.retry_on.isChecked()
        self.turns.setSuffix(" " + turns_word(t))
        self.turns.setEnabled(on)
        if not on:
            text = "Jak w oryginale: odmowa jest ostateczna i poseł nie wraca do końca gry."
        elif t == 1:
            text = ("Po odmowie poseł wraca w każdej następnej turze, dopóki gracz się nie zgodzi "
                    "(tak działał dawny przełącznik z zakładki „Poprawki”).")
        else:
            text = (f"Po odmowie propozycja wraca co {t} {turns_word(t)}: odmowa w turze T, "
                    f"następna propozycja w turze T + {t} i tak dalej, dopóki gracz się nie zgodzi.")
        self.retry_preview.setText(text)

    def _changed(self, *_):
        self._update()
        if not self._loading:
            self.on_change()

    def _box_changed(self):
        if self._loading:
            return
        self._refresh()
        self.on_change()

    def _ctx(self):
        """Wartosci wczytane z pliku, nadpisane tym, co pokazuja ramki (nastroj scalany polami)."""
        ctx = dict(self.loaded)
        for b in self.boxes:
            for key, val in b.values().items():
                if key == "queen_mood":
                    mood = dict(ctx.get(key, cp.QueenMood.ORIGINAL))
                    mood.update(val)
                    ctx[key] = mood
                else:
                    ctx[key] = val
        return ctx

    def _refresh(self):
        ctx = self._ctx()
        return all([b.refresh(ctx) for b in self.boxes])

    def valid(self):
        return self._refresh()

    def load(self, exe):
        self._loading = True
        if self.strength_ft:
            self.strength.setValue(exe.get("queen_strength"))
        if self.retry_ft:
            v = exe.get("queen_retry")
            self.retry_on.setChecked(v["on"])
            self.turns.setValue(v["turns"])
        self.loaded = {k: exe.get(k) for k in exe.features
                       if k.startswith("queen_") and k not in ("queen_strength", "queen_retry")}
        for b in self.boxes:
            b.load(self.loaded)
        self._loading = False
        self._update()
        self._refresh()

    def store(self, exe):
        if self.strength_ft:
            exe.set("queen_strength", self.strength.value())
        if self.retry_ft:
            exe.set("queen_retry", {"on": self.retry_on.isChecked(), "turns": self.turns.value()})
        for key, val in self._ctx().items():
            if key in exe.features:
                exe.set(key, val)
