"""Wspolna baza zakladek programu."""
from PySide6.QtWidgets import QWidget


class Tab(QWidget):
    """Zakladka programu.

    TITLE     napis na zakladce
    SCROLLED  czy owinac zakladke paskiem przewijania (False, gdy sama ma tabele)

    Umowa, z ktorej korzysta okno glowne:
        load(exe)   wpisuje w pola wartosci odczytane z pliku
        store(exe)  przepisuje wartosci z pol do pliku; ValueError = odmowa zapisu
        valid()     False, gdy na zakladce sa bledne dane (zaznaczone na czerwono)
    """

    TITLE = "?"
    SCROLLED = True

    def load(self, exe):
        raise NotImplementedError

    def store(self, exe):
        raise NotImplementedError

    def valid(self):
        return True
