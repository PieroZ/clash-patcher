"""Zakladka "Kody": tresc kodow (cheatow) wbudowanych w gre."""
from PySide6.QtWidgets import QFormLayout, QLabel, QLineEdit, QVBoxLayout

from clash_patcher import exe as cp
from clash_patcher.ui.info_window import info_row, paras
from clash_patcher.ui.tabs.base import Tab


class CheatsTab(Tab):
    TITLE = "Kody"

    def __init__(self, exe, on_change):
        super().__init__()
        self.ft = exe.features.get("cheats")
        lay = QVBoxLayout(self)
        lay.addLayout(info_row("Kody", paras(
            "W grze: przytrzymaj C, puść, wpisz kod i naciśnij Enter (w wersji niemieckiej "
            "klawisz P i zamienione Y/Z).",
            "Dozwolone znaki: litery a-z, cyfry, spacja i ; ' , . - =. Nowy kod nie może być "
            "dłuższy niż oryginalny, bo każdy leży w pliku w miejscu o stałej długości.")
            + (f"<p><b>Gdzie to jest w pliku</b></p><p>Pierwszy kod leży pod "
               f"<code>0x{self.ft.entries[0][0]:X}</code>, każdy następny w swoim stałym miejscu. "
               "Tekst jest zapisany znak po znaku z każdym bajtem XOR 0x32 i zakończony zerem, "
               "dlatego w pliku kody nie wyglądają jak zwykły tekst.</p>" if self.ft else ""),
            label="Opis"))
        self.edits = []
        self.warn = QLabel("")
        self.warn.setStyleSheet("color: #c0392b;")
        if self.ft:
            form = QFormLayout()
            for off, ln, info in self.ft.entries:
                ed = QLineEdit()
                ed.setMaxLength(ln)
                ed.setToolTip(f"offset 0x{off:X}, maks. {ln} znaków")
                ed.textEdited.connect(lambda _t, e=ed: self._sanitize(e))
                ed.textChanged.connect(on_change)
                ed.textChanged.connect(self._validate)
                lbl = QLabel(info)
                lbl.setWordWrap(True)
                form.addRow(ed, lbl)
                self.edits.append(ed)
            lay.addLayout(form)
        lay.addWidget(self.warn)
        lay.addStretch(1)

    def _sanitize(self, ed):
        txt = "".join(c for c in ed.text().lower() if c in cp.CHEAT_CHARS)
        if txt != ed.text():
            pos = ed.cursorPosition()
            ed.setText(txt)
            ed.setCursorPosition(min(pos, len(txt)))

    def _validate(self, *_):
        codes = [e.text() for e in self.edits]
        msgs = []
        if any(not c for c in codes):
            msgs.append("Pusty kod nie zostanie dopasowany do niczego.")
        dup = {c for c in codes if c and codes.count(c) > 1}
        if dup:
            msgs.append("Powtórzone kody (zadziała tylko pierwszy): " + ", ".join(sorted(dup)))
        self.warn.setText(" ".join(msgs))
        return not msgs

    def valid(self):
        return self._validate()

    def load(self, exe):
        if self.ft:
            for ed, code in zip(self.edits, exe.get("cheats")):
                ed.blockSignals(True)
                ed.setText(code)
                ed.blockSignals(False)
            self._validate()

    def store(self, exe):
        if self.ft:
            exe.set("cheats", [e.text() for e in self.edits])
