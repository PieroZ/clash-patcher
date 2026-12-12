"""Zakladka "Poprawki": poprawki bledow gry, kazda jednym przelacznikiem."""
from PySide6.QtWidgets import QCheckBox, QGroupBox, QLabel, QVBoxLayout

from clash_patcher.plural import places_word
from clash_patcher.ui.info_window import pin_feature_info
from clash_patcher.ui.qt_helpers import note_label
from clash_patcher.ui.tabs.base import Tab


class FixesTab(Tab):
    """Poprawki kodu gry (CodePatch) - kazda jako przelacznik."""
    TITLE = "Poprawki"

    def __init__(self, exe, on_change):
        super().__init__()
        self.on_change = on_change
        self._loading = False
        self.boxes = {}
        # funkcje wolane po kazdej zmianie przelacznika: inne zakladki pokazuja ostrzezenia
        # zalezne od tego, czy dana poprawka jest wlaczona
        self.listeners = []
        lay = QVBoxLayout(self)
        for ft in exe.profile["features"]:
            if getattr(ft, "kind", None) != "codepatch":
                continue
            box = QGroupBox(ft.title)
            bl = QVBoxLayout(box)
            if ft.description:
                bl.addWidget(QLabel(ft.description, wordWrap=True))
            cb = QCheckBox("Włączona")
            bl.addWidget(cb)
            if ft.key in exe.features:
                pin_feature_info(
                    box, ft, f"Poprawka zmienia {len(ft.sites)} {places_word(len(ft.sites))} "
                             "w pliku gry.")
                cb.toggled.connect(self._changed)
                self.boxes[ft.key] = cb
            else:
                cb.setEnabled(False)
                bl.addWidget(note_label("Niedostępna: " + exe.problems[ft.key]))
            lay.addWidget(box)
        lay.addStretch(1)

    def is_on(self, key):
        """Czy poprawka `key` jest w tej chwili zaznaczona (False, gdy jej tu nie ma)."""
        cb = self.boxes.get(key)
        return cb.isChecked() if cb is not None else False

    def _notify(self):
        for fn in self.listeners:
            fn()

    def _changed(self, *_):
        self._notify()
        if not self._loading:
            self.on_change()

    def load(self, exe):
        self._loading = True
        for key, cb in self.boxes.items():
            cb.setChecked(exe.get(key))
        self._loading = False
        self._notify()

    def store(self, exe):
        for key, cb in self.boxes.items():
            exe.set(key, cb.isChecked())
