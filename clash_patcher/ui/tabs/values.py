"""Zakladka "Punkty akcji": koszt i wymagane minimum PA przy dzieleniu i laczeniu."""
from PySide6.QtWidgets import QFormLayout, QGroupBox, QLabel, QSpinBox, QVBoxLayout

from clash_patcher.ui.info_window import info_row, paras, pin_feature_info
from clash_patcher.ui.tabs.base import Tab


class ValuesTab(Tab):
    """Punkty akcji: koszt i wymagane minimum osobno."""
    TITLE = "Punkty akcji"

    def __init__(self, exe, on_change):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.addLayout(info_row("Punkty akcji", paras(
            "Koszt to liczba PA, którą traci każda jednostka. Minimum to liczba PA, jaką każda "
            "jednostka musi mieć, żeby gra w ogóle pozwoliła na operację. "
            "Oryginalnie obie wynoszą 4.",
            "Szczegóły każdej z dwóch operacji są pod ikoną przy jej ramce."), label="Opis"))
        self.rows = {}
        for key in ("ap_split", "ap_join"):
            ft = exe.features.get(key)
            if not ft:
                continue
            box = QGroupBox(ft.title)
            bl = QVBoxLayout(box)
            pin_feature_info(box, ft)
            form = QFormLayout()
            cost, mn = QSpinBox(), QSpinBox()
            for sp in (cost, mn):
                sp.setRange(ft.lo, ft.hi)
                sp.setSuffix(" PA")
                sp.valueChanged.connect(on_change)
                sp.valueChanged.connect(self._validate)
            cost.setToolTip(f"offset 0x{ft.cost.value_offset:X}")
            mn.setToolTip("offset " + ", ".join(f"0x{i.value_offset:X}" for i in ft.minimums))
            form.addRow("Koszt:", cost)
            form.addRow("Wymagane minimum:", mn)
            bl.addLayout(form)
            warn = QLabel("")
            warn.setWordWrap(True)
            warn.setStyleSheet("color: #c0392b;")
            bl.addWidget(warn)
            lay.addWidget(box)
            self.rows[key] = (ft, cost, mn, warn)
        lay.addStretch(1)

    def _validate(self, *_):
        ok = True
        for ft, cost, mn, warn in self.rows.values():
            if not ft.clamped and mn.value() < cost.value():
                warn.setText("Minimum mniejsze niż koszt: jednostka z małą liczbą PA zejdzie poniżej zera "
                             "i dostanie ok. 250 PA (gra tu nie pilnuje zera).")
                ok = False
            else:
                warn.setText("")
        return ok

    def valid(self):
        return self._validate()

    def load(self, exe):
        for key, (ft, cost, mn, warn) in self.rows.items():
            v = exe.get(key)
            for sp, x in ((cost, v["cost"]), (mn, v["min"])):
                sp.blockSignals(True)
                sp.setValue(x)
                sp.blockSignals(False)
        self._validate()

    def store(self, exe):
        for key, (ft, cost, mn, warn) in self.rows.items():
            exe.set(key, {"cost": cost.value(), "min": mn.value()})
