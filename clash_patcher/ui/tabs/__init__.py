"""Zakladki programu, w kolejnosci, w jakiej pokazuje je okno glowne.

Nowa zakladka = nowy modul z klasa dziedziczaca po Tab (base.py) i jeden wpis w TABS.
Napis na zakladce jest w jej TITLE, zeby nie trzymac nazw osobno od samych zakladek.
"""
from clash_patcher.ui.tabs.base import Tab
from clash_patcher.ui.tabs.cheats import CheatsTab
from clash_patcher.ui.tabs.combat import CombatTab
from clash_patcher.ui.tabs.fixes import FixesTab
from clash_patcher.ui.tabs.production import ProductionTab
from clash_patcher.ui.tabs.queen import QueenTab
from clash_patcher.ui.tabs.random_units import RandomUnitsTab
from clash_patcher.ui.tabs.tiredness import TirednessTab
from clash_patcher.ui.tabs.values import ValuesTab
from clash_patcher.ui.tabs.walls import WallsTab

TABS = [
    RandomUnitsTab,
    ProductionTab,
    WallsTab,
    ValuesTab,
    CombatTab,
    TirednessTab,
    QueenTab,
    FixesTab,
    CheatsTab,
]

__all__ = ["TABS", "Tab", "CheatsTab", "CombatTab", "FixesTab", "ProductionTab",
           "QueenTab", "RandomUnitsTab", "TirednessTab", "ValuesTab", "WallsTab"]
