"""Zakladka "Walka": premia do obrony za okopanie."""
from PySide6.QtWidgets import QCheckBox, QGroupBox, QHBoxLayout, QLabel, QSpinBox, QVBoxLayout

from clash_patcher import exe as cp
from clash_patcher.ui.info_window import paras, pin_info
from clash_patcher.ui.tabs.base import Tab


class CombatTab(Tab):
    """Okopanie: oryginalne x1,25 albo staly bonus."""
    TITLE = "Walka"

    def __init__(self, exe, on_change):
        super().__init__()
        self.ft = exe.features.get("entrench")
        self.on_change = on_change
        lay = QVBoxLayout(self)
        box = QGroupBox("Okopanie: premia do obrony")
        bl = QVBoxLayout(box)
        intro = paras(
            "Oryginalnie gra mnoży obronę okopanej jednostki przez 1,25 (z zaokrągleniem w dół): "
            "obrona 1–3 nic nie zyskuje, 4–7 dostaje +1, 8–11 +2, 12–15 +3. "
            "Zamiast tego można ustawić stałą premię dla wszystkich jednostek.")
        if self.ft:
            sites = ", ".join(f"<code>0x{s[0]:X}</code>" for s in self.ft.sites)
            pin_info(box, "Okopanie: premia do obrony", intro + (
                "<p><b>Gdzie to jest w pliku</b></p>"
                f"<p>Zmieniany kod: {sites}. Program podmienia tam mnożenie przez 1,25 na "
                "dodanie stałej liczby i krótki skok; rozpoznaje oba stany, więc potrafi wrócić "
                "do oryginalnej reguły.</p>"))
        else:
            pin_info(box, "Okopanie: premia do obrony", intro)
        self.orig = QCheckBox("Oryginalna reguła (obrona × 1,25)")
        self.n = QSpinBox()
        self.n.setRange(0, 15)
        self.n.setPrefix("+")
        self.n.setSuffix(" do obrony")
        row = QHBoxLayout()
        row.addWidget(QLabel("Stała premia:"))
        row.addWidget(self.n)
        row.addStretch(1)
        bl.addWidget(self.orig)
        bl.addLayout(row)
        self.preview = QLabel("")
        self.preview.setWordWrap(True)
        bl.addWidget(self.preview)
        if not self.ft:
            box.setEnabled(False)
        lay.addWidget(box)
        lay.addStretch(1)
        self.orig.toggled.connect(self._changed)
        self.n.valueChanged.connect(self._changed)
        self._loading = False

    def value(self):
        return {"mode": "orig" if self.orig.isChecked() else "fixed", "n": self.n.value()}

    def _update(self):
        self.n.setEnabled(not self.orig.isChecked())
        v = self.value()
        parts = [f"{d}→{d + cp.EntrenchBonus.bonus(d, v)}" for d in (1, 3, 4, 7, 8, 12, 15)]
        self.preview.setText("Obrona po okopaniu: " + ", ".join(parts))

    def _changed(self, *_):
        self._update()
        if not self._loading:
            self.on_change()

    def load(self, exe):
        if not self.ft:
            return
        self._loading = True
        v = exe.get("entrench")
        self.orig.setChecked(v["mode"] == "orig")
        self.n.setValue(v["n"])
        self._loading = False
        self._update()

    def store(self, exe):
        if self.ft:
            exe.set("entrench", self.value())
