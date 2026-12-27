"""Ramki zakladki swiatyni: wszystkie tabele darow razem i sila darow."""
from PySide6.QtWidgets import (
    QDialog, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QSpinBox, QTabWidget, QVBoxLayout,
    QWidget)

from clash_patcher import exe as cp
from clash_patcher import manual
from clash_patcher.ui.gifts.table_box import GiftTableBox
from clash_patcher.ui.gifts.text_pane import GiftTextDialog
from clash_patcher.ui.info_window import paras, pin_feature_info, pin_info
from clash_patcher.ui.qt_helpers import note_label, secondary_style


class GiftsBox(QGroupBox):
    """Cztery tabele darow w zagniezdzonych zakladkach."""

    def __init__(self, exe, on_change):
        super().__init__("Dary świątyń i miejsc kultu: co i jak często można wylosować")
        self.boxes = {}
        self.on_change = on_change
        self.exe = exe
        self.texts_ft = exe.features.get("gift_texts")
        lay = QVBoxLayout(self)
        pin_info(
            self, "Dary świątyń i miejsc kultu",
            paras(manual.DESC_GIFTS,
                  "Liczba wpisów jest stała, bo tabele leżą w pliku jedna za drugą, więc nie da się "
                  "dopisać nowej pozycji. Można jednak zmienić każdemu wpisowi dar (efekt), "
                  "przedmiot, wagę i tekst, a waga 0 praktycznie go wyłącza. Jednostki, które "
                  "daje dar „nowy oddział”, ustawia się w dwóch listach powyżej.",
                  "Strzałki w kolumnie „Kolejność” zamieniają wpis z sąsiednim, razem z jego "
                  "tekstem. Kolejność zmienia szanse tylko na brzegach tabeli: pierwszy wpis ma "
                  "o jedną szansę więcej, niż wynika z jego wagi, a ostatni o jedną mniej.")
            + (paras(manual.DESC_GIFT_TEXTS) if self.texts_ft else "")
            + manual.DETAILS_GIFT_TABLES)
        if not self.texts_ft:
            lay.addWidget(note_label(
                "Tekstów w tym pliku zmienić nie można: "
                + exe.problems.get("gift_texts", "brak w tej wersji gry")
                + ". Ostatnia kolumna pokazuje, co gra wypisze."))
        self.tabs = QTabWidget()
        for key in ("gifts_christian_human", "gifts_christian_ai",
                    "gifts_pagan_human", "gifts_pagan_ai"):
            ft = exe.features.get(key)
            if not ft:
                continue
            box = GiftTableBox(ft, ft.read(exe.data), on_change,
                               self if self.texts_ft else None)
            self.tabs.addTab(box, ft.title)
            self.boxes[key] = box
        if self.boxes:
            lay.addWidget(self.tabs)
        else:
            lay.addWidget(note_label("Niedostępne: " + "; ".join(
                exe.problems.get(k, "brak w tej wersji gry") for k in
                ("gifts_christian_human", "gifts_pagan_human"))))
            self.setEnabled(False)
        self.budget = QLabel("")
        self.budget.setWordWrap(True)
        self.budget.setVisible(bool(self.texts_ft))
        lay.addWidget(self.budget)

    # --- teksty (wspolna pula bajtow czterech tabel)
    def texts(self, override=None):
        """{klucz tabeli: [[polski, angielski, trzeci], ...]} - stan pol w programie."""
        out = {}
        for key, box in self.boxes.items():
            rows = [list(row) for row in box.texts]
            if override and override[0] is box:
                rows[override[1]] = list(override[2]) + rows[override[1]][2:]
            out[key] = rows
        return out

    def used_bytes(self, override=None):
        return self.texts_ft.used(self.exe.data, self.texts(override))

    def edit_text(self, box, i):
        dlg = GiftTextDialog(
            self, f"{box.f.title}, wpis {i + 1}: tekst daru",
            box.texts[i][:2], box.orig_texts[i][:2],
            box.sprites[i].currentData() != -1,
            lambda texts: self.used_bytes((box, i, texts)), self.texts_ft.pool_size)
        if dlg.exec() != QDialog.Accepted:
            return
        new = dlg.texts()
        if new == box.texts[i][:2]:
            return
        box.texts[i][:2] = new
        box.show_text(i)
        self._update_budget()
        self.on_change()

    def _update_budget(self):
        if not self.texts_ft:
            return True
        used, pool = self.used_bytes(), self.texts_ft.pool_size
        self.budget.setText(
            f"Teksty darów zajmują {used} z {pool} bajtów wspólnego obszaru w pliku"
            + (f", trzeba skrócić je o {used - pool} B." if used > pool else
               f" (wolne {pool - used} B)."))
        self.budget.setStyleSheet("color: #c0392b;" if used > pool else secondary_style())
        return used <= pool

    def load(self, exe):
        self.exe = exe
        for key, box in self.boxes.items():
            box.load(exe.get(key))
        self._update_budget()

    def store(self, exe):
        for key, box in self.boxes.items():
            exe.set(key, box.value())
        if self.texts_ft:
            exe.set("gift_texts", self.texts())

    def refresh_effects(self, amounts):
        for box in self.boxes.values():
            box.refresh_effects(amounts)

    def valid(self):
        # bez skrotu logicznego - kazda zakladka ma odswiezyc swoje ostrzezenia
        return all([box.valid() for box in self.boxes.values()] + [self._update_budget()])


class GiftAmountsBox(QGroupBox):
    """Sila darow - liczby wpisane w kod gry, wspolne dla wszystkich czterech tabel."""

    def __init__(self, exe, on_change, on_amounts_changed):
        super().__init__("Siła darów: ile dokładnie dają")
        self.ft = exe.features.get("gift_amounts")
        self.on_change = on_change
        self.on_amounts_changed = on_amounts_changed
        # ustawiane przez okno glowne na stan przelacznika z zakladki "Poprawki": gdy poprawka
        # zmeczenia jest wlaczona, bajt sie nie przekreca i nie ma o czym ostrzegac
        self.tiredness_fixed = lambda: False
        self._loading = False
        self.spins = {}
        lay = QVBoxLayout(self)
        intro = ("Te liczby gra ma wpisane wprost w kodzie, a nie w tabeli, więc są wspólne dla "
                 "świątyń, miejsc kultu i zakopanych skarbów, i obowiązują zarówno gracza, jak i "
                 "komputer. Dotyczą każdej jednostki armii, która weszła do świątyni (poza złotem, "
                 "chłopami i dowódcami, których gra pomija).")
        if self.ft:
            pin_feature_info(self, self.ft, intro, extra=paras(self.ft.note))
        else:
            pin_info(self, "Siła darów świątyń i miejsc kultu", paras(intro))
        if not self.ft:
            lay.addWidget(note_label("Niedostępne: " + exe.problems.get(
                "gift_amounts", "w tej wersji gry nie są znane adresy tych liczb")))
            self.setEnabled(False)
            return
        grid = QGridLayout()
        for col, text in enumerate(("Dar", "Co robi", "Wartości")):
            head = QLabel(text)
            head.setStyleSheet("font-weight: bold;")
            grid.addWidget(head, 0, col)
        row = 1
        for gid in sorted(cp.GIFT_EFFECTS):
            amounts = self.ft.by_gift(gid)
            name = cp.GIFT_EFFECTS[gid][0]
            grid.addWidget(QLabel(f"{gid:02d}"), row, 0)
            grid.addWidget(QLabel(name), row, 1)
            if not amounts:
                none = QLabel("—")
                none.setToolTip("Ten dar nie ma w kodzie żadnej liczby do zmiany.")
                grid.addWidget(none, row, 2)
                row += 1
                continue
            cell = QWidget()
            cl = QHBoxLayout(cell)
            cl.setContentsMargins(0, 0, 0, 0)
            for a in amounts:
                cl.addWidget(QLabel(a.label + ":"))
                sp = QSpinBox()
                sp.setRange(a.lo, a.hi)
                tip = f"offset 0x{a.instr.value_offset:X}, zakres {a.lo}–{a.hi}"
                if a.note:
                    tip = a.note + "\n" + tip
                sp.setToolTip(tip)
                sp.valueChanged.connect(self._changed)
                cl.addWidget(sp)
                self.spins[a.key] = sp
            cl.addStretch(1)
            grid.addWidget(cell, row, 2)
            row += 1
        grid.setColumnStretch(3, 1)
        lay.addLayout(grid)
        self.warn = QLabel("")
        self.warn.setWordWrap(True)
        self.warn.setStyleSheet("color: #c0392b;")
        lay.addWidget(self.warn)

    def value(self):
        return {k: sp.value() for k, sp in self.spins.items()}

    def _validate(self):
        if not self.ft:
            return True
        msgs, ok = [], True
        lo, hi = self.spins.get("troops_min"), self.spins.get("troops_max")
        if lo is not None and hi is not None and lo.value() > hi.value():
            msgs.append("Dar „nowy oddział”: najmniejsza liczba jednostek jest większa od "
                        "największej, więc gra losowałaby z odwróconego zakresu.")
            ok = False
        big = [k for k in ("tired2", "tired14")
               if k in self.spins and self.spins[k].value() > cp.GiftAmounts.TIREDNESS_SAFE_ADD]
        if big and not self.tiredness_fixed():
            msgs.append(f"Dodanie więcej niż {cp.GiftAmounts.TIREDNESS_SAFE_ADD} zmęczenia przekręca "
                        "bajt ze znakiem: jednostki, które są już zmęczone,\nzamiast kary dostaną "
                        "zerowe zmęczenie (ten błąd ma też oryginalna KSIĘGA PLAG z +50).\n"
                        f"Naprawia to poprawka „{manual.TITLE_TIREDNESS_ADD}” na zakładce „Poprawki”.")
        self.warn.setText(" ".join(msgs))
        return ok

    def refresh_warnings(self):
        """Przeliczenie ostrzezen po zmianie, ktora nie jest zmiana tych pol (stan poprawek)."""
        self._validate()

    def valid(self):
        return self._validate()

    def _changed(self, *_):
        self._validate()
        if not self._loading:
            self.on_change()
            self.on_amounts_changed(self.value())

    def load(self, exe):
        if not self.ft:
            return
        self._loading = True
        for key, v in exe.get("gift_amounts").items():
            if key in self.spins:
                self.spins[key].setValue(v)
        self._loading = False
        self._validate()

    def store(self, exe):
        if self.ft:
            exe.set("gift_amounts", self.value())
