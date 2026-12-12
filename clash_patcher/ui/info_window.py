"""Ikona "i" przy tytule ramki i okienko, ktore ona otwiera.

Dzieki temu samo okno programu zostaje czyste: przy polach sa krotkie opisy,
a offsety i reszta szczegolow technicznych czekaja pod ikona.
"""
from html import escape

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QHBoxLayout, QStyle, QStyleOptionGroupBox, QTextBrowser,
    QToolButton, QVBoxLayout)

from clash_patcher import manual


class InfoDialog(QDialog):
    """Okno "szczegoly techniczne": offsety, instrukcje i nazwy funkcji gry."""

    def __init__(self, parent, title, html):
        super().__init__(parent)
        self.setWindowTitle("Szczegóły techniczne: " + title)
        self.resize(700, 560)
        lay = QVBoxLayout(self)
        view = QTextBrowser()
        view.setOpenExternalLinks(False)
        view.setHtml(html)
        lay.addWidget(view)
        buttons = QDialogButtonBox(QDialogButtonBox.Close)
        buttons.button(QDialogButtonBox.Close).setText("Zamknij")
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self.accept)
        lay.addWidget(buttons)


def paras(*texts):
    """Zwykly tekst -> akapity HTML okna opisu (puste pomijane)."""
    return "".join(f"<p>{escape(t)}</p>" for t in texts if t)


def info_button(title, html, label=""):
    """Ikona "i" otwierajaca okno opisu. None, gdy nie ma czego pokazac."""
    if not html:
        return None
    btn = QToolButton()
    btn.setIcon(btn.style().standardIcon(QStyle.SP_MessageBoxInformation))
    btn.setAutoRaise(True)
    btn.setCursor(Qt.PointingHandCursor)
    btn.setToolTip("Opis i szczegóły techniczne: co to zmienia w grze, offsety w pliku, instrukcje")
    btn.setAccessibleName("Opis: " + title)
    if label:
        btn.setText(" " + label)
        btn.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
    btn.clicked.connect(lambda: InfoDialog(btn.window(), title, html).exec())
    return btn


class _InfoCorner(QObject):
    """Trzyma ikone "i" w prawym gornym rogu ramki, na wysokosci jej tytulu."""

    def __init__(self, box, btn):
        super().__init__(box)          # zyje tak dlugo jak ramka
        self.box, self.btn = box, btn
        btn.setParent(box)
        box.installEventFilter(self)

    def eventFilter(self, obj, ev):
        if ev.type() in (QEvent.Resize, QEvent.Show, QEvent.LayoutRequest):
            self.btn.adjustSize()
            # tuz za tytulem ramki, a nie przy prawej krawedzi: ramka bywa szersza
            # niz widoczny obszar (zakladka w przewijanym panelu) i ikona by uciekla
            opt = QStyleOptionGroupBox()
            self.box.initStyleOption(opt)
            label = self.box.style().subControlRect(
                QStyle.CC_GroupBox, opt, QStyle.SC_GroupBoxLabel, self.box)
            self.btn.move(label.right() + 6,
                          label.center().y() - self.btn.height() // 2)
            self.btn.raise_()
        return False


def pin_info(box, title, html):
    """Przypina ikone "i" do rogu ramki zamiast zajmowac osobny wiersz."""
    btn = info_button(title, html)
    if btn is not None:
        _InfoCorner(box, btn)
    return btn


def pin_feature_info(box, ft, intro=None, extra=""):
    """pin_info dla znaleziska: opis + szczegoly techniczne, wszystko w oknie."""
    note = ft.note if intro is None else intro
    return pin_info(box, ft.title, paras(note) + extra + manual.feature_details(ft))


def info_row(title, html, label=""):
    """Wiersz z ikona "i" przy prawej krawedzi. Caly opis jest w oknie, nie przy polu."""
    row = QHBoxLayout()
    row.setContentsMargins(0, 0, 0, 0)
    row.addStretch(1)
    btn = info_button(title, html, label)
    if btn is not None:
        row.addWidget(btn, 0, Qt.AlignTop)
    return row
