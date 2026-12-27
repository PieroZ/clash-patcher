"""Plik .exe gry: co gdzie w nim lezy i jak to odczytac i zapisac.

Moduly:
    gamedata.py   nazwy i numery z gry: jednostki, dary, artefakty
    mazovia.py    strona kodowa tekstow w pliku (DOS)
    giftwindow.py okienko daru: szerokosci znakow, zawijanie wierszy, ostrzezenia
    fields.py     proste rodzaje znalezisk (instrukcja, lista ID, tabela, koszt)
    gifts.py      tabele darow swiatyn, ich teksty i sila
    queen.py      krolowa: prog sily krolestwa, powrot posla, proste liczby (koszty zachcianek,
                  odstepy, nastroj startowy, plec potomka, zemsta, zaraza)
    queen_mood.py krolowa: nastroj (progi, kroki, odmowa bez kary) - nowy kod w pliku
    queen_texts.py krolowa: teksty (zachcianki, nastroj, odejscie, potomkowie)
    queenwindow.py okna tekstow krolowej: limity, zawijanie wierszy, ostrzezenia
    tiredness.py  zmeczenie: mnoznik meczenia i odpoczynku jednostek pieszych
    walls.py      tabela kosztu i czasu rozbudowy murow
    cheats.py     kody (cheaty) wbudowane w gre
    codepatch.py  poprawki bledow gry: podmiana fragmentu kodu
    lefixups.py   tablica relokacji formatu LE (DOS/4GW) - potrzebna przy tekstach darow
    profiles/     adresy osobno dla kazdej obslugiwanej wersji gry
    exefile.py    wczytany plik + rozpoznany profil (klasa ExeFile)

Interfejs graficzny importuje ten pakiet jako `cp` i korzysta z nazw ponizej.
Nowe znalezisko = nowy wpis w profilu wersji gry (exe/profiles/), a nowy rodzaj
danych = nowa klasa z metodami check / read / write.
"""
from clash_patcher.exe.cheats import CHEAT_CHARS, CHEAT_INFO, CheatTable, cheat_entries
from clash_patcher.exe.codepatch import CodePatch, EntrenchBonus
from clash_patcher.exe.exefile import ExeFile
from clash_patcher.exe.fields import (
    CostWithMinimum, Instr, Instr32, LinkedValue, TechTable, UnitByteSet, UnitDwordList)
from clash_patcher.exe.gamedata import (
    ARTEFACT_NAMES, GIFT_COUNT, GIFT_EFFECTS, GIFT_REROLL_OK, UNIT_COUNT, UNIT_NAMES,
    artefact_label, gift_label, unit_label)
from clash_patcher.exe.giftwindow import (
    GIFT_LINES_CLEAN, GIFT_LINES_MAX, GIFT_TEXT_WIDTH, gift_text_problems, gift_text_width,
    gift_wrap)
from clash_patcher.exe.gifts import GiftAmount, GiftAmounts, GiftTable, GiftTexts
from clash_patcher.exe.lefixups import LeFixups
from clash_patcher.exe.mazovia import mazovia_decode, mazovia_encode, mazovia_text
from clash_patcher.exe.profiles import PROFILES
from clash_patcher.exe.queen import (
    QueenFlight, QueenHeirSex, QueenInterval, QueenRetry, QueenStrength, QueenValue,
    QueenWhimCosts)
from clash_patcher.exe.queen_mood import QueenMood
from clash_patcher.exe.queen_texts import QueenTexts
from clash_patcher.exe.queenwindow import (
    QUEEN_TEXT_MAX, QUEEN_TEXT_WINDOWS, queen_text_problems, queen_wrap)
from clash_patcher.exe.tiredness import FootRecovery, TirednessGain
from clash_patcher.exe.walls import WallTable

__all__ = [
    "ARTEFACT_NAMES", "CHEAT_CHARS", "CHEAT_INFO", "CheatTable", "CodePatch", "CostWithMinimum",
    "EntrenchBonus", "ExeFile", "FootRecovery", "GIFT_COUNT", "GIFT_EFFECTS", "GIFT_LINES_CLEAN",
    "GIFT_LINES_MAX", "GIFT_REROLL_OK", "GIFT_TEXT_WIDTH", "GiftAmount", "GiftAmounts",
    "GiftTable", "GiftTexts", "Instr", "Instr32", "LeFixups", "LinkedValue", "PROFILES",
    "QUEEN_TEXT_MAX", "QUEEN_TEXT_WINDOWS", "QueenFlight", "QueenHeirSex", "QueenInterval",
    "QueenMood", "QueenRetry", "QueenStrength", "QueenTexts", "QueenValue", "QueenWhimCosts",
    "TechTable", "TirednessGain", "UNIT_COUNT", "UNIT_NAMES", "UnitByteSet", "UnitDwordList", "WallTable",
    "artefact_label", "cheat_entries", "gift_label", "gift_text_problems", "gift_text_width",
    "gift_wrap", "mazovia_decode", "mazovia_encode", "mazovia_text", "queen_text_problems", "queen_wrap",
    "unit_label",
]
