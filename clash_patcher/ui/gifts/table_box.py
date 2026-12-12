"""Tabela jednej listy darow: co, z jaka szansa i z jakim przedmiotem."""
import textwrap

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox, QHBoxLayout, QHeaderView, QLabel, QPushButton, QSpinBox, QTableWidget,
    QToolButton, QVBoxLayout, QWidget)

from clash_patcher import exe as cp
from clash_patcher.ui.qt_helpers import pct, read_only_item


class GiftTableBox(QWidget):
    """Jedna z czterech tabel losowania darow: numer daru, przedmiot i waga kazdego wpisu."""
    COL_NO, COL_MOVE, COL_GIFT, COL_SPRITE, COL_WEIGHT, COL_CHANCE, COL_TEXT, COL_EDIT = range(8)

    def __init__(self, feature, entries, on_change, owner=None):
        super().__init__()
        self.f = feature
        self.on_change = on_change
        self.owner = owner            # GiftsBox, gdy teksty da sie zmieniac (inaczej None)
        self._loading = False
        self.n = len(entries)
        self.texts = [list(e["texts"]) for e in entries]
        self.orig_texts = [list(e["texts"]) for e in entries]
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.table = QTableWidget(self.n, 8)
        self.table.setHorizontalHeaderLabels(
            ["#", "Kolejność", "Dar (co się stanie)", "Przedmiot (obrazek i dźwięk)", "Waga",
             "Szansa", "Tekst w grze (polski)", ""])
        self.table.verticalHeader().setVisible(False)
        self.table.setWordWrap(False)   # tekst w jednym wierszu (skrocony „…”), calosc w podpowiedzi
        self.table.cellDoubleClicked.connect(self._cell_double_clicked)
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(self.COL_TEXT, QHeaderView.Stretch)
        for c in (self.COL_NO, self.COL_MOVE, self.COL_GIFT, self.COL_SPRITE, self.COL_WEIGHT,
                  self.COL_CHANCE, self.COL_EDIT):
            hh.setSectionResizeMode(c, QHeaderView.ResizeToContents)
        self.gifts, self.sprites, self.weights, self.movers = [], [], [], []
        for i in range(self.n):
            off = feature.entry_offset(i)
            num = read_only_item(str(i + 1))
            num.setToolTip(f"offsety w pliku: dar 0x{off:X}, waga 0x{off + 4:X}, "
                           f"obrazek 0x{off + 8:X}, wskaźniki tekstów 0x{off + 12:X}")
            self.table.setItem(i, self.COL_NO, num)
            self.table.setCellWidget(i, self.COL_MOVE, self._move_cell(i))
            cb_gift = QComboBox()
            for gid in sorted(cp.GIFT_EFFECTS):
                cb_gift.addItem(cp.gift_label(gid), gid)
            cb_gift.setMinimumWidth(260)
            cb_gift.currentIndexChanged.connect(self._changed)
            self.table.setCellWidget(i, self.COL_GIFT, cb_gift)
            self.gifts.append(cb_gift)
            cb_spr = QComboBox()
            for sid in sorted(cp.ARTEFACT_NAMES):
                cb_spr.addItem(cp.artefact_label(sid), sid)
            cb_spr.setMinimumWidth(240)
            cb_spr.setToolTip("Obrazek z temple.s32 pokazywany w okienku i jednocześnie numer "
                              "dźwięku sfx\\artefakt\\N.wav (przy „bez obrazka” gra odtwarza "
                              "dźwięk 7 i nie rysuje nic).")
            cb_spr.currentIndexChanged.connect(self._changed)
            self.table.setCellWidget(i, self.COL_SPRITE, cb_spr)
            self.sprites.append(cb_spr)
            sp = QSpinBox()
            sp.setRange(0, cp.GiftTable.MAX_WEIGHT)
            sp.valueChanged.connect(self._changed)
            self.table.setCellWidget(i, self.COL_WEIGHT, sp)
            self.weights.append(sp)
            self.table.setItem(i, self.COL_CHANCE, read_only_item())
            self.table.setItem(i, self.COL_TEXT, read_only_item())
            btn = QPushButton("Zmień…")
            btn.setToolTip("Zmienia tekst, który gra pokaże w okienku tego daru")
            btn.setEnabled(owner is not None)
            btn.clicked.connect(lambda _=False, row=i: self.edit_text(row))
            self.table.setCellWidget(i, self.COL_EDIT, btn)
        lay.addWidget(self.table)
        self.summary = QLabel("")
        self.summary.setWordWrap(True)
        lay.addWidget(self.summary)
        self.warn = QLabel("")
        self.warn.setWordWrap(True)
        self.warn.setStyleSheet("color: #c0392b;")
        lay.addWidget(self.warn)

    def _move_cell(self, i):
        """Przyciski w gore / w dol: zamieniaja wpis z sasiednim."""
        what = ("dar, przedmiot, wagę i tekst" if self.owner is not None else
                "dar, przedmiot i wagę (tekstów w tym pliku zmienić nie można, więc zostają "
                "na swoich miejscach)")
        cell = QWidget()
        cl = QHBoxLayout(cell)
        cl.setContentsMargins(2, 0, 2, 0)
        cl.setSpacing(2)
        cl.setAlignment(Qt.AlignCenter)
        pair = []
        for arrow, step, name, where in ((Qt.UpArrow, -1, "w górę", "powyżej"),
                                         (Qt.DownArrow, 1, "w dół", "poniżej")):
            btn = QToolButton()
            btn.setArrowType(arrow)
            btn.setToolTip(f"Zamienia ten wpis z wpisem {where}: {what}")
            btn.setAccessibleName(f"Wpis {i + 1}: przesuń {name}")
            btn.setEnabled(0 <= i + step < self.n)
            btn.clicked.connect(lambda _=False, row=i, s=step: self.move(row, s))
            cl.addWidget(btn)
            pair.append(btn)
        self.movers.append(pair)
        return cell

    # --- dane
    def _row(self, i):
        return self.gifts[i].currentData(), self.sprites[i].currentData(), self.weights[i].value()

    def _set_row(self, i, gift, sprite, weight):
        self.gifts[i].setCurrentIndex(self.gifts[i].findData(gift))
        idx = self.sprites[i].findData(sprite)
        if idx < 0:                          # obrazek, ktorego nie ma na liscie - dopisz go
            self.sprites[i].addItem(cp.artefact_label(sprite), sprite)
            idx = self.sprites[i].findData(sprite)
        self.sprites[i].setCurrentIndex(idx)
        self.weights[i].setValue(weight)

    def load(self, entries):
        self._loading = True
        for i, e in enumerate(entries[:self.n]):
            self._set_row(i, e["gift"], e["sprite"], e["weight"])
            self.texts[i] = list(e["texts"])
            self.orig_texts[i] = list(e["texts"])
            self.show_text(i)
        self._loading = False
        self._update()

    def move(self, i, step):
        """Zamienia wpis `i` z sasiednim (`step` -1: z wyzszym, +1: z nizszym).

        Tekst przechodzi razem z wpisem tylko wtedy, gdy teksty da sie zapisac - inaczej zostaje
        na miejscu, bo ostatnia kolumna ma pokazywac to, co gra naprawde wypisze."""
        j = i + step
        if not 0 <= j < self.n:
            return
        a, b = self._row(i), self._row(j)
        self._loading = True
        self._set_row(i, *b)
        self._set_row(j, *a)
        if self.owner is not None:
            for rows in (self.texts, self.orig_texts):
                rows[i], rows[j] = rows[j], rows[i]
            self.show_text(i)
            self.show_text(j)
        self._loading = False
        self._update()
        # zaznaczenie i fokus ida za przesunietym wpisem, wiec kolejne naciskanie spacji
        # przesuwa go dalej
        self.table.selectRow(j)
        btn = self.movers[j][0 if step < 0 else 1]
        (btn if btn.isEnabled() else self.movers[j][1 if step < 0 else 0]).setFocus()
        self.on_change()

    def show_text(self, i):
        pl, en = self.texts[i][0], self.texts[i][1]
        item = self.table.item(i, self.COL_TEXT)
        item.setText(" ".join(pl.split())[:70])
        # podpowiedzi Qt nie zawijaja zwyklego tekstu same - lamiemy go recznie
        item.setToolTip("\n\n".join(textwrap.fill(" ".join(t.split()), 90)
                                    for t in (pl, en) if t.strip()))

    def edit_text(self, i):
        if self.owner is not None:
            self.owner.edit_text(self, i)

    def _cell_double_clicked(self, row, col):
        if col == self.COL_TEXT:
            self.edit_text(row)

    def value(self):
        return [{"gift": self.gifts[i].currentData(),
                 "sprite": self.sprites[i].currentData(),
                 "weight": self.weights[i].value()} for i in range(self.n)]

    def refresh_effects(self, amounts):
        """Odswieza opisy darow po zmianie liczb w sekcji „Siła darów”."""
        for cb in self.gifts:
            for pos in range(cb.count()):
                cb.setItemText(pos, cp.gift_label(cb.itemData(pos), amounts))

    # --- liczenie szans i kontrola
    def _update(self):
        ws = [sp.value() for sp in self.weights]
        total = sum(ws)
        chances = cp.GiftTable.chances(ws)
        for i, c in enumerate(chances):
            self.table.item(i, self.COL_CHANCE).setText(f"{c} / {total} = {pct(c, total)}"
                                                        if total else str(c))
        self.summary.setText(
            f"Suma wag: {total}. Gra losuje liczbę od 0 do {max(total - 1, 0)}, więc pierwszy wpis "
            f"ma o jedną szansę więcej, niż wynika z jego wagi, a ostatni o jedną mniej.")
        msgs, ok = [], True
        if total <= 0:
            msgs.append("Suma wag musi być większa od zera. Przy zerze gra losuje z pustego "
                        "zakresu i wynik jest nieprzewidywalny.")
            ok = False
        dead = [i + 1 for i, c in enumerate(chances) if c <= 0]
        if dead:
            msgs.append("Wpisy, których gra nigdy nie wylosuje: " + ", ".join(map(str, dead)) + ".")
        if self.f.human and not self._has_reroll_gift(chances):
            msgs.append("W misjach 2, 6, 12 i 16 gra losuje dla gracza tak długo, aż trafi na dar "
                        "„nowy oddział” albo „brak efektu”, a w tej tabeli żaden osiągalny wpis nie "
                        "ma takiego daru, więc gra zawiesiłaby się w tych misjach.")
            ok = False
        self.warn.setText(" ".join(msgs))
        return ok

    def _has_reroll_gift(self, chances):
        return any(self.gifts[i].currentData() in cp.GIFT_REROLL_OK and chances[i] > 0
                   for i in range(self.n))

    def valid(self):
        return self._update()

    def _changed(self, *_):
        self._update()
        if not self._loading:
            self.on_change()
