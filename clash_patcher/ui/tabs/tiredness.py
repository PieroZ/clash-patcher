"""Zakladka "Zmeczenie": jak szybko jednostki sie mecza i jak szybko odpoczywaja."""
from PySide6.QtWidgets import QGroupBox, QLabel, QVBoxLayout

from clash_patcher.ui.info_window import pin_feature_info
from clash_patcher.ui.qt_helpers import note_label
from clash_patcher.ui.tabs.base import Tab
from clash_patcher.ui.widgets import FactorField


class TirednessTab(Tab):
    TITLE = "Zmęczenie"
    BOXES = (("tiredness_gain", "Męczenie się jednostek"),
             ("foot_recovery", "Regeneracja zmęczenia jednostek pieszych"))

    def __init__(self, exe, on_change):
        super().__init__()
        self.on_change = on_change
        self._loading = False
        self.fields, self.previews = {}, {}
        lay = QVBoxLayout(self)
        for key, title in self.BOXES:
            ft = exe.features.get(key)
            box = QGroupBox(ft.title if ft else title)
            bl = QVBoxLayout(box)
            field = FactorField()
            bl.addWidget(field)
            lay.addWidget(box)
            if ft is None:
                box.setEnabled(False)
                lay.addWidget(note_label(
                    "Niedostępne: " + exe.problems.get(key, "brak w tej wersji gry")))
                continue
            pin_feature_info(box, ft)
            preview = QLabel("")
            preview.setWordWrap(True)
            bl.addWidget(preview)
            field.changed.connect(self._changed)
            self.fields[key], self.previews[key] = (ft, field), preview
        lay.addStretch(1)

    def _preview_text(self, key, ft, factor):
        if key == "tiredness_gain":
            n = ft.points(factor)
            text = (f"Walka oraz tura skończona z mniej niż 4 PA: +{n} zmęczenia "
                    f"(w oryginale +{ft.BASE}).")
            return text + (" Jednostki w ogóle się nie męczą." if n == 0 else "")
        turn, castle = ft.points(factor)
        text = (f"Jednostka piesza, która w poprzedniej turze stała: −{turn} zmęczenia na turę "
                f"(w oryginale −{ft.TURN}); w zamku lub twierdzy: −{castle} (w oryginale −{ft.CASTLE}).")
        if turn == 0:
            text += (" Jednostki piesze same nie odpoczywają wcale: zmęczenie zdejmują im tylko "
                     "dary świątyń i skarbów, a przy 100 nie mają punktów akcji.")
        return text

    def _update(self):
        for key, (ft, field) in self.fields.items():
            self.previews[key].setText(self._preview_text(key, ft, field.value()))

    def _changed(self):
        self._update()
        if not self._loading:
            self.on_change()

    def load(self, exe):
        self._loading = True
        for key, (_, field) in self.fields.items():
            field.setValue(exe.get(key))
        self._loading = False
        self._update()

    def store(self, exe):
        for key, (_, field) in self.fields.items():
            exe.set(key, field.value())
