"""Widgety wspolne dla zakladek."""
from PySide6.QtWidgets import (
    QGridLayout, QGroupBox, QHBoxLayout, QLabel, QSpinBox, QVBoxLayout)

from clash_patcher import exe as cp
from clash_patcher.ui.info_window import pin_feature_info
from clash_patcher.ui.qt_helpers import unit_combo


class DwordListBox(QGroupBox):
    """Lista losowanych jednostek (swiatynia / port)."""

    def __init__(self, feature, on_change):
        super().__init__(feature.title)
        self.f = feature
        self.on_change = on_change
        lay = QVBoxLayout(self)
        pin_feature_info(self, feature)
        grid = QGridLayout()
        self.combos = []
        for i in range(feature.size):
            cb = unit_combo()
            cb.currentIndexChanged.connect(self._changed)
            num = QLabel(f"{i + 1}.")
            num.setToolTip(f"offset 0x{feature.offset + 4 * i:X}")
            cb.setMinimumWidth(220)
            grid.addWidget(num, i, 0)
            grid.addWidget(cb, i, 1)
            self.combos.append(cb)
        grid.setColumnStretch(2, 1)
        lay.addLayout(grid)
        row = QHBoxLayout()
        row.addWidget(QLabel("Losowane pozycje:"))
        self.active = QSpinBox()
        self.active.setRange(1, feature.size)
        self.active.setToolTip("Gra losuje tylko spośród pierwszych N pozycji "
                               f"(wartość w kodzie pod 0x{feature.count_instr.value_offset:X})")
        self.active.valueChanged.connect(self._changed)
        row.addWidget(self.active)
        row.addStretch(1)
        lay.addLayout(row)
        self.chance = QLabel("")
        lay.addWidget(self.chance)
        self._loading = False

    def load(self, val):
        self._loading = True
        for cb, uid in zip(self.combos, val["units"]):
            cb.setCurrentIndex(cb.findData(uid))
        self.active.setValue(val["active"])
        self._loading = False
        self._update()

    def value(self):
        return {"units": [cb.currentData() for cb in self.combos], "active": self.active.value()}

    def _update(self):
        n = self.active.value()
        for i, cb in enumerate(self.combos):
            cb.setEnabled(i < n)
        counts = {}
        for cb in self.combos[:n]:
            counts[cb.currentData()] = counts.get(cb.currentData(), 0) + 1
        parts = [f"{cp.UNIT_NAMES[u]} {100 * c / n:.0f}%" for u, c in
                 sorted(counts.items(), key=lambda kv: -kv[1])]
        self.chance.setText("Szanse: " + ", ".join(parts))

    def _changed(self, *_):
        if self._loading:
            return
        self._update()
        self.on_change()
