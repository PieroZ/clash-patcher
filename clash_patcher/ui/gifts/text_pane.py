"""Opis daru: pisanie tekstu z podgladem zawijania wierszy jak w grze."""
from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QLabel, QPlainTextEdit, QTabWidget, QVBoxLayout, QWidget)

from clash_patcher import exe as cp
from clash_patcher.plural import lines_word
from clash_patcher.ui.info_window import info_row, paras


class GiftTextPane(QWidget):
    """Jeden tekst daru: pole do pisania, podglad zlamania wierszy i ostrzezenia.

    Z `checker` (wrap(raw), problems(text), width, clean_lines) panel sluzy do innego okienka gry,
    np. do tekstow krolowej; bez niego liczy tak jak okienko daru."""

    def __init__(self, on_change, caption="Tak gra złamie wiersze w okienku daru:", checker=None):
        super().__init__()
        self.on_change = on_change
        self.checker = checker
        self._loading = False
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 6, 0, 0)
        self.edit = QPlainTextEdit()
        self.edit.setTabChangesFocus(True)
        self.edit.textChanged.connect(self._changed)
        lay.addWidget(self.edit, 3)
        lay.addWidget(QLabel(caption))
        self.preview = QPlainTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setLineWrapMode(QPlainTextEdit.NoWrap)
        lay.addWidget(self.preview, 2)
        self.info = QLabel("")
        self.info.setWordWrap(True)
        lay.addWidget(self.info)
        self.warn = QLabel("")
        self.warn.setWordWrap(True)
        self.warn.setStyleSheet("color: #b9770e;")
        lay.addWidget(self.warn)
        self.err = QLabel("")
        self.err.setWordWrap(True)
        self.err.setStyleSheet("color: #c0392b;")
        lay.addWidget(self.err)

    def text(self):
        return self.edit.toPlainText()

    def load(self, text):
        self._loading = True
        self.edit.setPlainText(text)
        self._loading = False
        self.update_view()

    def problems(self, with_sprite=True):
        if self.checker is not None:
            return self.checker.problems(self.text())
        return cp.gift_text_problems(self.text(), with_sprite)

    def errors(self, with_sprite=True):
        return self.problems(with_sprite)[0]

    def update_view(self, with_sprite=True):
        raw, _ = cp.mazovia_encode(self.text())
        if self.checker is not None:
            lines, _ = self.checker.wrap(raw)
            width, clean = self.checker.width, self.checker.clean_lines
        else:
            lines, _ = cp.gift_wrap(raw)
            width, clean = cp.GIFT_TEXT_WIDTH, cp.GIFT_LINES_CLEAN
        out = []
        for i, ln in enumerate(lines):
            mark = " ←" if i >= clean else ""
            out.append(f"{i + 1}. {cp.mazovia_decode(ln)}{mark}")
        self.preview.setPlainText("\n".join(out))
        widest = max((cp.gift_text_width(ln) for ln in lines), default=0)
        self.info.setText(f"{len(lines)} {lines_word(len(lines))}, najszerszy "
                          f"{widest} z {width} px, {len(raw)} B.")
        errors, warnings = self.problems(with_sprite)
        self.warn.setText(" ".join(warnings))
        self.warn.setVisible(bool(warnings))
        self.err.setText(" ".join(errors))
        self.err.setVisible(bool(errors))

    def _changed(self):
        if not self._loading:
            self.on_change()


class GiftTextDialog(QDialog):
    """Edytor obu tekstow jednego wpisu tabeli darow."""

    def __init__(self, parent, title, texts, original, with_sprite, used, pool):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.original = original
        self.with_sprite = with_sprite
        self.used, self.pool = used, pool
        lay = QVBoxLayout(self)
        lay.addLayout(info_row(title, paras(
            "Zakładka „Tekst polski” to tekst, który zobaczy gracz w polskiej wersji gry "
            "(numer języka 0). Zakładka „Tekst angielski” w polskiej wersji nigdy się nie "
            "pokaże, ale zajmuje miejsce w tej samej puli bajtów, więc jego skrócenie zwalnia "
            "miejsce na dłuższy tekst polski.",
            "Enter wymusza złamanie wiersza, a znak % jest zakazany."), label="Opis"))
        self.tabs = QTabWidget()
        self.panes = [GiftTextPane(self._changed), GiftTextPane(self._changed)]
        self.tabs.addTab(self.panes[0], "Tekst polski")
        self.tabs.addTab(self.panes[1], "Tekst angielski")
        lay.addWidget(self.tabs)
        self.budget = QLabel("")
        self.budget.setWordWrap(True)
        lay.addWidget(self.budget)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.restore = bb.addButton("Przywróć", QDialogButtonBox.ResetRole)
        self.restore.setToolTip("Wstawia teksty z pliku na dysku")
        self.restore.clicked.connect(self._restore)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        self.ok = bb.button(QDialogButtonBox.Ok)
        lay.addWidget(bb)
        for pane, text in zip(self.panes, texts):
            pane.load(text)
        self.resize(820, 620)
        self._changed()

    def texts(self):
        return [pane.text() for pane in self.panes]

    def _restore(self):
        for pane, text in zip(self.panes, self.original):
            pane.load(text)
        self._changed()

    def _changed(self):
        self.panes[0].update_view(self.with_sprite)
        self.panes[1].update_view(self.with_sprite)
        used = self.used(self.texts())
        over = used - self.pool
        self.budget.setText(f"Wszystkie teksty darów zajmą {used} z {self.pool} bajtów."
                            + (f" Trzeba skrócić teksty o {over} B." if over > 0 else
                               f" Wolne: {-over} B."))
        self.budget.setStyleSheet("color: #c0392b;" if over > 0 else "")
        bad = self.panes[0].errors(self.with_sprite) or self.panes[1].errors(self.with_sprite)
        self.ok.setEnabled(not bad and over <= 0)
