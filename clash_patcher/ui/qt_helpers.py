"""Drobne pomocniki Qt uzywane w calym programie."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import (
    QApplication, QComboBox, QLabel, QScrollArea, QTableWidgetItem)

from clash_patcher import exe as cp


def unit_combo(current=None):
    cb = QComboBox()
    for uid in range(cp.UNIT_COUNT):
        cb.addItem(cp.unit_label(uid), uid)
    if current is not None:
        cb.setCurrentIndex(cb.findData(current))
    return cb


def scrolled(widget):
    sa = QScrollArea()
    sa.setWidgetResizable(True)
    sa.setWidget(widget)
    return sa


def secondary_style():
    """Styl szarego tekstu pomocniczego.

    W jasnym motywie to palette(mid), ale w ciemnym ten kolor jest prawie taki sam jak tlo
    (Windows 11: #282828 na #1e1e1e), wiec tam bierzemy kolor posredni miedzy tekstem a tlem."""
    pal = QApplication.palette()
    fg, bg = pal.color(QPalette.WindowText), pal.color(QPalette.Window)
    if bg.lightness() >= fg.lightness():
        return "color: palette(mid);"
    mix = QColor(*(round(0.6 * f + 0.4 * b) for f, b in zip(fg.getRgb()[:3], bg.getRgb()[:3])))
    return f"color: {mix.name()};"


def note_label(text):
    lbl = QLabel(text)
    lbl.setWordWrap(True)
    lbl.setStyleSheet(secondary_style())
    return lbl


def fit_table_height(table):
    """Tabela pokazuje wszystkie wiersze naraz - przewija ja dopiero zakladka.
    Wiersze maja zwykla wysokosc (jak w tabeli kuzni): bez resizeRowsToContents, bo przed pokazaniem
    okna kolumna tekstu jest waska i zawiniety tekst robil wiersze kilka razy wyzsze.
    Bez gornego ograniczenia: gdy wyliczona wysokosc okaze sie za mala, zostanie puste miejsce,
    a nie obciety wiersz."""
    h = table.horizontalHeader().height() + 2 * table.frameWidth() + 2
    for r in range(table.rowCount()):
        h += table.rowHeight(r)
    table.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    table.setMinimumHeight(h)


def read_only_item(text=""):
    item = QTableWidgetItem(text)
    item.setFlags(item.flags() & ~Qt.ItemIsEditable)
    return item


def pct(part, total):
    if total <= 0:
        return "–"
    return f"{100.0 * part / total:.1f}".replace(".", ",") + "%"
