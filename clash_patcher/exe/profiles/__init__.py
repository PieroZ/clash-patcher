"""Adresy znalezisk osobno dla kazdej obslugiwanej wersji gry.

Jedna wersja gry = jeden modul z jednym slownikiem: name, size (rozmiar pliku, po nim
program rozpoznaje wersje) i features (lista znalezisk). Nowa wersja gry = nowy modul
i jeden wpis nizej.

Wszystkie adresy to offsety w pliku - te same, ktore pokazuje HxD.
"""
from clash_patcher.exe.profiles.dos_pl import DOS_PL
from clash_patcher.exe.profiles.win95 import WIN95

PROFILES = {
    "dos_pl": DOS_PL,
    "win95": WIN95,
}
