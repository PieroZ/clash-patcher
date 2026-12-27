"""Zakladka "Swiatynia i port": co mozna wylosowac i wszystko o darach."""
from PySide6.QtWidgets import QVBoxLayout

from clash_patcher.ui.gifts.boxes import GiftAmountsBox, GiftsBox
from clash_patcher.ui.qt_helpers import fit_table_height
from clash_patcher.ui.tabs.base import Tab
from clash_patcher.ui.widgets import DwordListBox


class RandomUnitsTab(Tab):
    TITLE = "Świątynia i port"

    def __init__(self, exe, on_change):
        super().__init__()
        lay = QVBoxLayout(self)
        self.boxes = {}
        for key in ("temple", "temple_mission"):
            if key in exe.features:
                box = DwordListBox(exe.features[key], on_change)
                lay.addWidget(box)
                self.boxes[key] = box
        self.gifts = GiftsBox(exe, on_change)
        self.amounts = GiftAmountsBox(exe, on_change, self.gifts.refresh_effects)
        lay.addWidget(self.amounts)
        lay.addWidget(self.gifts)
        for key in ("port",):
            if key in exe.features:
                box = DwordListBox(exe.features[key], on_change)
                lay.addWidget(box)
                self.boxes[key] = box
        lay.addStretch(1)

    def load(self, exe):
        for k, box in self.boxes.items():
            box.load(exe.get(k))
        self.amounts.load(exe)
        if "gift_amounts" in exe.features:
            self.gifts.refresh_effects(exe.get("gift_amounts"))
        self.gifts.load(exe)
        for box in self.gifts.boxes.values():
            fit_table_height(box.table)

    def store(self, exe):
        for k, box in self.boxes.items():
            exe.set(k, box.value())
        self.amounts.store(exe)
        self.gifts.store(exe)

    def valid(self):
        ok_amounts = self.amounts.valid()
        ok_gifts = self.gifts.valid()
        return ok_amounts and ok_gifts
