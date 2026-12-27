"""Zakladka "Kuznia, warsztat, poziomy": wymagania budowy jednostek."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox, QHBoxLayout, QHeaderView, QLabel, QSpinBox, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget)

from clash_patcher import exe as cp
from clash_patcher.ui.info_window import info_row, paras
from clash_patcher.ui.tabs.base import Tab


class ProductionTab(Tab):
    """Kuznia / warsztat / minimalny poziom - tabela jednostek."""
    TITLE = "Kuźnia, warsztat, poziomy"
    SCROLLED = False     # zakladka sama ma tabele z paskiem przewijania
    COL_FORGE, COL_WORKSHOP, COL_LVL_OTHER, COL_LVL_T2 = 2, 3, 4, 5

    def __init__(self, exe, on_change):
        super().__init__()
        self.exe = exe
        self.on_change = on_change
        self._loading = False
        lay = QVBoxLayout(self)
        lay.addLayout(info_row("Kuźnia, warsztat, poziomy", paras(
            "Zaznacz, które jednostki wymagają kuźni lub warsztatu, i ustaw minimalny poziom "
            "zaawansowania budynku. Poziom 5 oznacza „nigdy” (maksymalny poziom w grze to 4).",
            "Kolumny poziomu odpowiadają dwóm typom budynków: typ 2 w rekordzie budynku to "
            "zamek, a typ 1 to twierdza."), label="Opis"))
        self.counter = QLabel("")
        lay.addWidget(self.counter)
        self.table = QTableWidget(cp.UNIT_COUNT, 6)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Jednostka", "Kuźnia", "Warsztat", "Poziom: twierdza (typ 1)", "Poziom: zamek (typ 2)"])
        self.table.verticalHeader().setVisible(False)
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(1, QHeaderView.Stretch)
        for c in (0, 2, 3, 4, 5):
            hh.setSectionResizeMode(c, QHeaderView.ResizeToContents)
        self.checks = {}
        self.spins = {}
        tech = exe.features.get("tech")
        for uid in range(cp.UNIT_COUNT):
            self.table.setItem(uid, 0, QTableWidgetItem(f"{uid:02X}"))
            self.table.setItem(uid, 1, QTableWidgetItem(cp.UNIT_NAMES[uid]))
            for col, key in ((self.COL_FORGE, "forge"), (self.COL_WORKSHOP, "workshop")):
                cb = QCheckBox()
                cb.setEnabled(key in exe.features)
                cb.toggled.connect(self._changed)
                w = QWidget()
                l = QHBoxLayout(w)
                l.setContentsMargins(0, 0, 0, 0)
                l.setAlignment(Qt.AlignCenter)
                l.addWidget(cb)
                self.table.setCellWidget(uid, col, w)
                self.checks[(uid, key)] = cb
            for col, t2 in ((self.COL_LVL_OTHER, False), (self.COL_LVL_T2, True)):
                sp = QSpinBox()
                sp.setRange(0, 7)
                sp.setSpecialValueText("0")
                sp.setEnabled(tech is not None)
                if tech:
                    sp.setToolTip(f"offset 0x{tech.addr(uid, t2):X}")
                sp.valueChanged.connect(self._changed)
                self.table.setCellWidget(uid, col, sp)
                self.spins[(uid, t2)] = sp
        for item in (self.table.item(r, c) for r in range(cp.UNIT_COUNT) for c in (0, 1)):
            item.setFlags(item.flags() & ~Qt.ItemIsEditable)
        lay.addWidget(self.table)

    def load(self, exe):
        self._loading = True
        for key in ("forge", "workshop"):
            sel = set(exe.get(key)) if key in exe.features else set()
            for uid in range(cp.UNIT_COUNT):
                self.checks[(uid, key)].setChecked(uid in sel)
        if "tech" in exe.features:
            for uid, (other, t2) in exe.get("tech").items():
                self.spins[(uid, False)].setValue(other)
                self.spins[(uid, True)].setValue(t2)
        self._loading = False
        self._update_counter()

    def selected(self, key):
        return [uid for uid in range(cp.UNIT_COUNT) if self.checks[(uid, key)].isChecked()]

    def _update_counter(self):
        parts = []
        ok = True
        for key, name in (("forge", "kuźnia"), ("workshop", "warsztat")):
            if key in self.exe.features:
                n, mx = len(self.selected(key)), self.exe.features[key].max_units
                parts.append(f"{name}: {n} / {mx}")
                ok &= n <= mx
        self.counter.setText("Zajętość list: " + ", ".join(parts) +
                             ("" if ok else "  (za dużo jednostek, lista się nie zmieści!)"))
        self.counter.setStyleSheet("" if ok else "color: #c0392b; font-weight: bold;")
        return ok

    def _changed(self, *_):
        if self._loading:
            return
        self._update_counter()
        self.on_change()

    def valid(self):
        return self._update_counter()

    def store(self, exe):
        for key in ("forge", "workshop"):
            if key in exe.features:
                # zachowaj kolejnosc oryginalnej listy, nowe dopisz na koncu
                old = exe.get(key)
                sel = self.selected(key)
                exe.set(key, [u for u in old if u in sel] + [u for u in sel if u not in old])
        if "tech" in exe.features:
            exe.set("tech", {uid: (self.spins[(uid, False)].value(), self.spins[(uid, True)].value())
                             for uid in range(cp.UNIT_COUNT)})
