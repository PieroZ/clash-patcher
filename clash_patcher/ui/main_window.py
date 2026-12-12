"""Okno glowne: pasek narzedzi, zakladki, wczytywanie i zapis pliku gry."""
import os
import shutil

from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QFileDialog, QLabel, QMainWindow, QMessageBox, QPlainTextEdit,
    QTabWidget, QToolBar, QVBoxLayout)

from clash_patcher import APP_NAME
from clash_patcher import exe as cp
from clash_patcher.ui.qt_helpers import scrolled
from clash_patcher.ui.tabs import TABS, FixesTab, RandomUnitsTab
from clash_patcher.version import __version__


class MainWindow(QMainWindow):
    def __init__(self, path=None):
        super().__init__()
        self.exe = None
        self.dirty = False
        self.resize(1280, 864)
        tb = QToolBar("Plik")
        self.addToolBar(tb)
        for text, slot in (("Otwórz…", self.open_dialog), ("Zapisz", self.save),
                           ("Zapisz jako…", self.save_as), ("Pokaż zmiany", self.show_changes),
                           ("Cofnij niezapisane", self.reload),
                           ("Przywróć oryginał (.bak)", self.restore_backup)):
            act = QAction(text, self)
            act.triggered.connect(slot)
            tb.addAction(act)
            setattr(self, "act_" + slot.__name__, act)
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self._set_title()
        self._enable(False)
        if path:
            self.load(path)
        else:
            self.tabs.addTab(QLabel(f"  {APP_NAME} {__version__}\n\n"
                                    "  Otwórz plik CLASH.EXE (DOS, polska wersja) albo clash95.exe."), "Start")

    def _enable(self, on):
        for name in ("save", "save_as", "show_changes", "reload", "restore_backup"):
            getattr(self, "act_" + name).setEnabled(on)

    def _set_title(self):
        name = os.path.basename(self.exe.path) if self.exe else "brak pliku"
        self.setWindowTitle(f"{APP_NAME} {__version__}: {name}{' *' if self.dirty else ''}")

    def _mark(self, *_):
        if not self.dirty:
            self.dirty = True
            self._set_title()

    # --- plik
    def open_dialog(self):
        if not self._confirm_discard():
            return
        path, _ = QFileDialog.getOpenFileName(self, "Plik gry", "", "Pliki exe (*.exe *.EXE);;Wszystkie (*.*)")
        if path:
            self.load(path)

    def load(self, path):
        try:
            exe = cp.ExeFile(path)
        except Exception as e:
            QMessageBox.critical(self, "Nie można otworzyć", str(e))
            return
        self.exe = exe
        self.dirty = False
        self.tabs.clear()
        self.pages = [tab(exe, self._mark) for tab in TABS]
        by_class = {type(page): page for page in self.pages}
        self._link_tiredness_fix(by_class[RandomUnitsTab], by_class[FixesTab])
        for page in self.pages:
            page.load(exe)
            self.tabs.addTab(scrolled(page) if page.SCROLLED else page, page.TITLE)
        info = QPlainTextEdit()
        info.setReadOnly(True)
        lines = [f"{APP_NAME} {__version__}", "", exe.profile["name"], exe.path, ""]
        for ft in exe.profile["features"]:
            state = "OK" if ft.key in exe.features else "WYŁĄCZONE: " + exe.problems[ft.key]
            lines.append(f"{ft.title}: {state}")
        info.setPlainText("\n".join(lines))
        self.tabs.addTab(info, "Informacje")
        self._enable(True)
        self.dirty = False
        self._set_title()
        if exe.problems:
            QMessageBox.warning(self, "Uwaga",
                                "Część ustawień wyłączono, bo bajty w pliku nie wyglądają jak w oryginale:\n\n"
                                + "\n".join(exe.problems.values()))
        self.statusBar().showMessage(exe.profile["name"])

    @staticmethod
    def _link_tiredness_fix(units, fixes):
        """Ostrzezenie o przekrecaniu zmeczenia znika, gdy poprawka zmeczenia jest wlaczona.

        Wolane przed `load` kazdej zakladki, bo FixesTab po wczytaniu stanu z pliku sam odswieza
        ostrzezenie przez `listeners`."""
        units.amounts.tiredness_fixed = lambda: fixes.is_on("tiredness_add")
        fixes.listeners.append(units.amounts.refresh_warnings)

    def _collect(self):
        for page in self.pages:
            if not page.valid():
                QMessageBox.warning(self, "Popraw dane", "Na jednej z zakładek są błędy (zaznaczone na czerwono).")
                return False
        for page in self.pages:
            try:
                page.store(self.exe)
            except ValueError as e:        # znalezisko odmawia zapisu takiej wartosci
                self.exe.data = bytearray(self.exe.original)
                QMessageBox.critical(self, "Nie można zapisać", str(e))
                return False
        return True

    def _changes_text(self):
        ch = self.exe.changes()
        if not ch:
            return "Brak zmian względem pliku na dysku."
        # sasiadujace bajty w jedno miejsce - inaczej jedna zmiana tekstu daru (kilkanascie
        # tysiecy bajtow) nadpisalaby wszystkie pozostale
        runs = []
        for o, a, b in ch:
            if runs and runs[-1][0] + len(runs[-1][1]) == o:
                runs[-1][1].append(a)
                runs[-1][2].append(b)
            else:
                runs.append((o, [a], [b]))
        lines = [f"Zmienione bajty: {len(ch)} w {len(runs)} miejscach", ""]
        for o, old, new in runs[:300]:
            if len(old) <= 8:
                lines.append(f"0x{o:06X}: {bytes(old).hex(' ').upper()} -> "
                             f"{bytes(new).hex(' ').upper()}")
            else:
                lines.append(f"0x{o:06X}–0x{o + len(old) - 1:06X}: {len(old)} bajtów")
        if len(runs) > 300:
            lines.append("…")
        return "\n".join(lines)

    def show_changes(self):
        if not self.exe or not self._collect():
            return
        dlg = QDialog(self)
        dlg.setWindowTitle("Zmiany do zapisania")
        l = QVBoxLayout(dlg)
        t = QPlainTextEdit(self._changes_text())
        t.setReadOnly(True)
        l.addWidget(t)
        bb = QDialogButtonBox(QDialogButtonBox.Close)
        bb.rejected.connect(dlg.reject)
        l.addWidget(bb)
        dlg.resize(420, 480)
        dlg.exec()

    def save(self, path=None):
        if not self.exe or not self._collect():
            return
        n = len(self.exe.changes())
        target = path or self.exe.path
        had_backup = os.path.exists(target + ".bak")
        try:
            self.exe.save(target)
        except OSError as e:
            QMessageBox.critical(self, "Błąd zapisu", str(e))
            return
        self.dirty = False
        self._set_title()
        msg = f"Zapisano {n} zmienionych bajtów do {target}."
        if not had_backup and os.path.exists(target + ".bak"):
            msg += f" Kopia oryginału: {os.path.basename(target)}.bak"
        self.statusBar().showMessage(msg)

    def save_as(self):
        if not self.exe:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Zapisz jako", self.exe.path, "Pliki exe (*.exe *.EXE)")
        if path:
            self.save(path)

    def reload(self):
        if self.exe:
            self.load(self.exe.path)

    def restore_backup(self):
        if not self.exe:
            return
        bak = self.exe.path + ".bak"
        if not os.path.exists(bak):
            QMessageBox.information(self, "Brak kopii", "Kopia .bak powstaje przy pierwszym zapisie.")
            return
        if QMessageBox.question(self, "Przywrócić?", f"Nadpisać {self.exe.path} kopią {bak}?") != QMessageBox.Yes:
            return
        shutil.copy2(bak, self.exe.path)
        self.load(self.exe.path)
        self.statusBar().showMessage("Przywrócono oryginał z kopii .bak")

    def _confirm_discard(self):
        if not self.dirty:
            return True
        return QMessageBox.question(self, "Niezapisane zmiany", "Porzucić niezapisane zmiany?") == QMessageBox.Yes

    def closeEvent(self, ev):
        if self._confirm_discard():
            ev.accept()
        else:
            ev.ignore()
