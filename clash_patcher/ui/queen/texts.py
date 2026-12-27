"""Zakladka krolowej: edycja kosztow i tekstow zachcianek oraz pozostalych tekstow krolowej.

Teksty wszystkich grup leza w jednych, wspolnych obszarach pliku, wiec stan tekstow trzyma jeden
QueenTextState, a ramki (tabela zachcianek, ramka pozostalych tekstow) i okno edycji korzystaja z niego.
"""
import copy
import textwrap
from html import escape

from PySide6.QtCore import QRect, Qt, QTimer
from PySide6.QtGui import QFontMetrics, QPalette
from PySide6.QtWidgets import (
    QApplication, QDialog, QDialogButtonBox, QGridLayout, QGroupBox, QHBoxLayout, QHeaderView,
    QLabel, QPushButton, QSpinBox, QStyle, QStyledItemDelegate, QStyleOptionViewItem, QTableWidget,
    QTabWidget, QVBoxLayout, QWidget)

from clash_patcher import exe as cp
from clash_patcher import manual
from clash_patcher.exe.queenwindow import QUEEN_CASTLE_NAME_MAX
from clash_patcher.ui.gifts.text_pane import GiftTextPane
from clash_patcher.ui.info_window import info_row, paras, pin_info
from clash_patcher.ui.qt_helpers import fit_table_height, note_label, read_only_item, secondary_style

TEXT_GROUPS = ("marriage", "mood", "flee", "heir")      # grupy poza zachciankami (te sa w tabeli)


class _WrappedTextDelegate(QStyledItemDelegate):
    """Kolumna z calym, zawijanym tekstem: rysuje i liczy wysokosc tak samo.

    Zwykle rysowanie komorki zostawiamy stylowi, ale on liczy wysokosc wiersza dla innej
    szerokosci tekstu niz ta, w ktorej rysuje: styl Windows 11 przesuwa tekst o 6 px w prawo
    (miejsce na znacznik zaznaczenia), a wysokosc liczy dla pelnej szerokosci. Tekst tuz na
    granicy linii dostawal wiec jedna linie za malo i konczyl sie wielokropkiem. Tu tlo
    i zaznaczenie rysuje styl, a tekst rysujemy sami w prostokacie tekstu, ktory podaje styl
    (SE_ItemViewItemText, z tymi samymi marginesami co zwykle), i z tego samego prostokata
    liczymy wysokosc."""
    PAD_Y = 4

    @staticmethod
    def _style(widget):
        return widget.style() if widget is not None else QApplication.style()

    def _text_rect(self, opt):
        style = self._style(opt.widget)
        margin = style.pixelMetric(QStyle.PM_FocusFrameHMargin, None, opt.widget) + 1
        rect = style.subElementRect(QStyle.SE_ItemViewItemText, opt, opt.widget)
        return rect.adjusted(margin, self.PAD_Y, -margin, -self.PAD_Y)

    def height_for(self, view, text, cell_width):
        """Wysokosc komorki o szerokosci cell_width (bez linii siatki) potrzebna na caly tekst."""
        opt = QStyleOptionViewItem()
        opt.initFrom(view)
        opt.widget, opt.font, opt.text = view, view.font(), text
        opt.features = QStyleOptionViewItem.HasDisplay | QStyleOptionViewItem.WrapText
        probe = 1 << 20
        opt.rect = QRect(0, 0, cell_width, probe)
        box = self._text_rect(opt)
        flags = Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap
        text_h = QFontMetrics(opt.font).boundingRect(QRect(0, 0, box.width(), probe), flags, text).height()
        return text_h + (probe - box.height())

    def paint(self, painter, option, index):
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        text, opt.text = opt.text, ""
        widget = opt.widget
        style = self._style(widget)
        text_rect = self._text_rect(opt)
        style.drawControl(QStyle.CE_ItemViewItem, opt, painter, widget)
        if not text:
            return
        if not opt.state & QStyle.State_Enabled:
            group = QPalette.Disabled
        elif opt.state & QStyle.State_Active:
            group = QPalette.Normal
        else:
            group = QPalette.Inactive
        role = QPalette.HighlightedText if opt.state & QStyle.State_Selected else QPalette.Text
        painter.save()
        painter.setFont(opt.font)
        painter.setPen(opt.palette.color(group, role))
        painter.drawText(text_rect, Qt.AlignLeft | Qt.AlignVCenter | Qt.TextWordWrap, text)
        painter.restore()


def _preview(text):
    """Caly tekst polski (zawijany przez widzet), bez obcinania."""
    return text.strip()


def _centered(widget):
    """Pole w komorce tabeli wysrodkowane w pionie - wiersze rosna razem z tekstem."""
    cell = QWidget()
    cl = QHBoxLayout(cell)
    cl.setContentsMargins(2, 0, 2, 0)
    cl.setAlignment(Qt.AlignVCenter)
    cl.addWidget(widget)
    return cell


def _tooltip(pl, en):
    # podpowiedzi Qt nie zawijaja zwyklego tekstu same - lamiemy go recznie
    return "\n\n".join(textwrap.fill(" ".join(t.split()), 90) for t in (pl, en) if t.strip())


class _Checker:
    """Reguly okna jednego tekstu krolowej dla GiftTextPane."""

    def __init__(self, group, index):
        self.group, self.index = group, index
        win = cp.QUEEN_TEXT_WINDOWS[group]
        self.width, self.clean_lines = win.width, win.clean_lines

    def wrap(self, raw):
        return cp.queen_wrap(raw, self.group)

    def problems(self, text):
        return cp.queen_text_problems(text, self.group, self.index)


class QueenTextState:
    """Teksty krolowej wspolne dla ramek: aktualne, oryginalne z pliku i dostepne miejsce."""

    def __init__(self, exe):
        self.exe = exe
        self.ft = exe.features.get("queen_texts")
        self.texts, self.orig = {}, {}
        self.capacity = self.ft.pool_size if self.ft else 0
        self.listeners = []
        if self.ft is not None and hasattr(exe, "get"):
            self.load(exe)

    def load(self, exe):
        self.exe = exe
        if self.ft is None:
            return
        self.set_texts(exe.get("queen_texts"))

    def set_texts(self, texts):
        self.texts = copy.deepcopy(texts)
        self.orig = copy.deepcopy(texts)

    def merged(self, override=None):
        out = copy.deepcopy(self.texts)
        if override:
            group, index, pair = override
            out[group][index][:2] = list(pair)
        return out

    def used(self, override=None):
        return self.ft.used(self.exe.data, self.merged(override)) if self.ft else 0

    def fits(self, override=None):
        return self.ft.fits(self.exe.data, self.merged(override)) if self.ft else True

    def errors(self):
        """Opisy tekstow z bledami (nie powinno ich byc w oryginale)."""
        out = []
        for group, rows in self.texts.items():
            labels = manual.QUEEN_TEXT_ROW_LABELS[group]
            for i, row in enumerate(rows):
                for text in row[:2]:
                    if cp.queen_text_problems(text, group, i)[0]:
                        out.append(f"{manual.QUEEN_TEXT_GROUP_TITLES[group]}: {labels[i]}")
                        break
        return out

    def edit(self, parent, group, index, title):
        """Otwiera okno edycji tekstu; True, gdy tekst sie zmienil."""
        dlg = QueenTextDialog(parent, title, group, index, self.texts[group][index][:2],
                              self.orig[group][index][:2], self)
        if dlg.exec() != QDialog.Accepted:
            return False
        new = dlg.texts()
        if new == self.texts[group][index][:2]:
            return False
        self.texts[group][index][:2] = new
        for fn in self.listeners:
            fn()
        return True


class QueenTextDialog(QDialog):
    """Edytor polskiego i angielskiego tekstu jednego wpisu tekstow krolowej."""

    def __init__(self, parent, title, group, index, texts, original, state):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.group, self.index = group, index
        self.original, self.state = original, state
        win = cp.QUEEN_TEXT_WINDOWS[group]
        lay = QVBoxLayout(self)
        about = [
            f"Ten tekst gra pokazuje w oknie: {win.where}. Zakładka „Tekst polski” to tekst, który "
            "zobaczy gracz w polskiej wersji gry (numer języka 0). Zakładka „Tekst angielski” "
            "w polskiej wersji nigdy się nie pokaże, ale zajmuje miejsce w tych samych obszarach "
            "pliku, więc jej skrócenie zwalnia miejsce na dłuższy tekst polski.",
            f"Enter wymusza złamanie wiersza. Po sformatowaniu tekst może mieć najwyżej "
            f"{cp.QUEEN_TEXT_MAX} bajtów."]
        if index in win.castle_name:
            about.append("Ten tekst może zawierać jedno %s: gra wstawia tam nazwę zamku (do "
                         f"{QUEEN_CASTLE_NAME_MAX} znaków). Żaden inny znak % nie jest dozwolony.")
        else:
            about.append("Znak % jest zakazany.")
        lay.addLayout(info_row(title, paras(*about), label="Opis"))
        caption = f"Tak gra złamie wiersze ({win.where}):"
        checker = _Checker(group, index)
        self.tabs = QTabWidget()
        self.panes = [GiftTextPane(self._changed, caption, checker),
                      GiftTextPane(self._changed, caption, checker)]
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
        for pane in self.panes:
            pane.update_view()
        override = (self.group, self.index, self.texts())
        used, cap = self.state.used(override), self.state.capacity
        fits = self.state.fits(override)
        text = f"Teksty królowej zajmą {used} z {cap} bajtów."
        if fits:
            text += f" Wolne: {max(cap - used, 0)} B."
        elif used > cap:
            text += f" Trzeba skrócić teksty o {used - cap} B."
        else:
            text += " Teksty nie mieszczą się w kawałkach pliku, w których leżą - trzeba je skrócić."
        self.budget.setText(text)
        self.budget.setStyleSheet("" if fits else "color: #c0392b;")
        bad = self.panes[0].errors() or self.panes[1].errors()
        self.ok.setEnabled(not bad and fits)


def _info_html(fts):
    """Tresc okna ⓘ ramki: tytul, opis i szczegoly kazdego znaleziska ramki."""
    html = ""
    for ft in fts:
        html += f"<p><b>{escape(ft.title)}</b></p>" + paras(ft.note) + manual.feature_details(ft)
    return html


class QueenWhimsBox(QGroupBox):
    """Tabela 25 zachcianek: koszt (liczba) i tekst (okno edycji) kazdej."""
    KEYS = ("queen_whim_costs",)
    MOOD_FIELDS = ()
    COL_NO, COL_COST, COL_TEXT, COL_EDIT = range(4)

    def __init__(self, exe, on_change, state):
        super().__init__("Zachcianki: koszt i tekst każdej prośby")
        self.on_change = on_change
        self.state = state
        self.ft = exe.features.get("queen_whim_costs")
        self._loading = False
        lay = QVBoxLayout(self)
        fts = [ft for ft in (self.ft, state.ft) if ft is not None]
        if fts:
            pin_info(self, self.title(), _info_html(fts))
        if self.ft is None:
            lay.addWidget(note_label("Niedostępne: koszty zachcianek — "
                                     + exe.problems.get("queen_whim_costs", "brak w tej wersji gry")))
        if state.ft is None:
            lay.addWidget(note_label("Niedostępne: teksty królowej — "
                                     + exe.problems.get("queen_texts", "brak w tej wersji gry")))
        n = cp.QueenWhimCosts.COUNT
        self.table = QTableWidget(n, 4)
        self.table.setObjectName("queen_whims_table")
        self.table.setHorizontalHeaderLabels(["#", "Koszt", "Tekst w grze (polski)", ""])
        self.table.verticalHeader().setVisible(False)
        self.table.setWordWrap(True)    # caly tekst, zawijany do szerokosci kolumny
        self._text_delegate = _WrappedTextDelegate(self.table)
        self.table.setItemDelegateForColumn(self.COL_TEXT, self._text_delegate)
        self.table.cellDoubleClicked.connect(self._cell_double_clicked)
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(self.COL_TEXT, QHeaderView.Stretch)
        for c in (self.COL_NO, self.COL_COST, self.COL_EDIT):
            hh.setSectionResizeMode(c, QHeaderView.ResizeToContents)
        # wysokosc wierszy liczona po ulozeniu okna (zmiana szerokosci kolumny tekstu zmienia
        # zawijanie, a ta wysokosc tabeli i pasek przewijania zakladki - stad odlozenie do petli zdarzen)
        self._fit_timer = QTimer(self)
        self._fit_timer.setSingleShot(True)
        self._fit_timer.setInterval(0)
        self._fit_timer.timeout.connect(self._fit_rows)
        hh.sectionResized.connect(self._section_resized)
        self.spins, self.buttons = [], []
        for i in range(n):
            self.table.setItem(i, self.COL_NO, read_only_item(str(i + 1)))
            sp = QSpinBox()
            sp.setObjectName(f"queen_whim_cost_{i}")
            sp.setRange(cp.QueenWhimCosts.MIN, cp.QueenWhimCosts.MAX)
            sp.setValue(cp.QueenWhimCosts.ORIGINAL[i])
            tip = f"w oryginale {cp.QueenWhimCosts.ORIGINAL[i]}"
            if self.ft is not None:
                tip = f"offset 0x{self.ft.entry_offset(i):X}, " + tip
            sp.setToolTip(tip)
            sp.setEnabled(self.ft is not None)
            sp.valueChanged.connect(self._changed)
            self.table.setCellWidget(i, self.COL_COST, _centered(sp))
            self.spins.append(sp)
            self.table.setItem(i, self.COL_TEXT, read_only_item())
            btn = QPushButton("Zmień…")
            btn.setObjectName(f"queen_whim_text_{i}")
            btn.setToolTip("Zmienia tekst, który gra pokaże w oknie tej zachcianki")
            btn.setEnabled(state.ft is not None)
            btn.clicked.connect(lambda _=False, row=i: self.edit_text(row))
            self.table.setCellWidget(i, self.COL_EDIT, _centered(btn))
            self.buttons.append(btn)
        lay.addWidget(self.table)
        state.listeners.append(self.show_texts)
        self.show_texts()

    # --- protokol ramki
    def load(self, values):
        if "queen_texts" in values:
            self.state.set_texts(values["queen_texts"])
        costs = values.get("queen_whim_costs")
        if costs is not None:
            self._loading = True
            for sp, v in zip(self.spins, costs):
                sp.setValue(v)
            self._loading = False
        self.show_texts()

    def values(self):
        if self.ft is None:
            return {}
        return {"queen_whim_costs": [sp.value() for sp in self.spins]}

    def refresh(self, ctx):
        self.show_texts()
        return self.state.fits()

    # --- teksty
    def show_texts(self):
        rows = self.state.texts.get("whim", [])
        for i in range(self.table.rowCount()):
            item = self.table.item(i, self.COL_TEXT)
            if i < len(rows):
                item.setText(_preview(rows[i][0]))
                item.setToolTip(_tooltip(rows[i][0], rows[i][1]))
            else:
                item.setText("")
                item.setToolTip("")
        self._fit_rows()

    def _fit_rows(self):
        """Wysokosc wierszy wedlug zawinietego tekstu, a tabela pokazuje je wszystkie naraz.

        Liczona od nowa po kazdej zmianie szerokosci kolumny tekstu: przed pokazaniem okna
        kolumna jest waska i wiersze wychodza za wysokie, pozniej sie wyrownuja.
        Wysokosc tekstu liczy _WrappedTextDelegate, ktory ten tekst rysuje - dla szerokosci
        komorki bez linii siatki, tak jak przy rysowaniu."""
        t = self.table
        t.resizeRowsToContents()        # pola kosztu i przyciski
        cell_width = t.columnWidth(self.COL_TEXT) - (1 if t.showGrid() else 0)
        for r in range(t.rowCount()):
            item = t.item(r, self.COL_TEXT)
            text = item.text() if item is not None else ""
            if text:
                need = self._text_delegate.height_for(t, text, cell_width)
                if need > t.rowHeight(r):
                    t.setRowHeight(r, need)
        fit_table_height(t)

    def _section_resized(self, index, _old, _new):
        if index == self.COL_TEXT:
            self._fit_timer.start()

    def edit_text(self, i):
        if self.state.ft is None:
            return
        if self.state.edit(self, "whim", i, f"Zachcianka {i + 1}: tekst"):
            self.on_change()

    def _cell_double_clicked(self, row, col):
        if col == self.COL_TEXT:
            self.edit_text(row)

    def _changed(self, *_):
        if not self._loading:
            self.on_change()


class QueenTextsBox(QGroupBox):
    """Pozostale teksty krolowej: propozycja malzenstwa, nastroj, odejscie i narodziny potomka."""
    KEYS = ("queen_texts",)
    MOOD_FIELDS = ()

    def __init__(self, exe, on_change, state):
        super().__init__("Teksty królowej")
        self.on_change = on_change
        self.state = state
        lay = QVBoxLayout(self)
        if state.ft is not None:
            pin_info(self, self.title(), _info_html([state.ft]))
        else:
            lay.addWidget(note_label("Niedostępne: "
                                     + exe.problems.get("queen_texts", "brak w tej wersji gry")))
        grid = QGridLayout()
        self.previews, self.buttons = {}, {}
        row = 0
        for group in TEXT_GROUPS:
            head = QLabel(manual.QUEEN_TEXT_GROUP_TITLES[group])
            head.setStyleSheet("font-weight: bold;")
            if group == "flee":
                head.setToolTip("Teksty 2–4 mogą zawierać jedno %s: gra wstawia tam nazwę zamku.")
            grid.addWidget(head, row, 0, 1, 3)
            row += 1
            for i, label in enumerate(manual.QUEEN_TEXT_ROW_LABELS[group]):
                grid.addWidget(QLabel(label), row, 0)
                prev = QLabel("")
                prev.setWordWrap(True)
                grid.addWidget(prev, row, 1)
                btn = QPushButton("Zmień…")
                btn.setObjectName(f"queen_text_{group}_{i}")
                btn.setEnabled(state.ft is not None)
                btn.clicked.connect(lambda _=False, g=group, k=i, lb=label: self.edit_text(g, k, lb))
                grid.addWidget(btn, row, 2)
                self.previews[(group, i)] = prev
                self.buttons[(group, i)] = btn
                row += 1
        grid.setColumnStretch(1, 1)
        lay.addLayout(grid)
        self.budget = QLabel("")
        self.budget.setObjectName("queen_texts_budget")
        self.budget.setWordWrap(True)
        self.budget.setVisible(state.ft is not None)
        lay.addWidget(self.budget)
        state.listeners.append(self.update_view)
        self.update_view()

    # --- protokol ramki
    def load(self, values):
        if "queen_texts" in values:
            self.state.set_texts(values["queen_texts"])
        self.update_view()

    def values(self):
        if self.state.ft is None:
            return {}
        return {"queen_texts": copy.deepcopy(self.state.texts)}

    def refresh(self, ctx):
        return self.update_view()

    # --- widok
    def edit_text(self, group, index, label):
        title = f"{manual.QUEEN_TEXT_GROUP_TITLES[group]}: {label}"
        if self.state.edit(self, group, index, title):
            self.on_change()

    def update_view(self):
        for (group, i), prev in self.previews.items():
            rows = self.state.texts.get(group, [])
            if i < len(rows):
                prev.setText(_preview(rows[i][0]))
                prev.setToolTip(_tooltip(rows[i][0], rows[i][1]))
            else:
                prev.setText("")
                prev.setToolTip("")
        if self.state.ft is None:
            return True
        used, cap = self.state.used(), self.state.capacity
        fits = self.state.fits()
        bad = self.state.errors()
        text = f"Teksty królowej zajmują {used} z {cap} bajtów w obszarach pliku"
        if not fits:
            text += (f", trzeba skrócić je o {used - cap} B." if used > cap else
                     ", ale nie mieszczą się w kawałkach pliku, w których leżą.")
        else:
            text += f" (wolne {max(cap - used, 0)} B)."
        if bad:
            text += " Teksty z błędami: " + ", ".join(bad) + "."
        self.budget.setText(text)
        self.budget.setStyleSheet("color: #c0392b;" if (not fits or bad) else secondary_style())
        return fits and not bad
