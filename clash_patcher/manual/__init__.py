"""Teksty, ktore program pokazuje czlowiekowi o samych znaleziskach.

    text.py     krotkie opisy: co dane ustawienie zmienia w grze
    details.py  szczegoly techniczne (HTML) do okienka pod ikona "i": offsety,
                instrukcje, zrodla informacji

Podzial jest celowy: przy polach w oknie programu maja byc tylko krotkie opisy,
a sciany szarego tekstu z offsetami siedza w okienkach "i".
"""
from clash_patcher.manual.details import (
    DETAILS_GIFT_TABLES, details_codepatch, details_cost_min, details_gift_amounts,
    details_temple, details_temple_mission, details_walls, feature_details)
from clash_patcher.manual.text import (
    DESC_GIFT_TEXTS, DESC_GIFTS, DESC_GOD_ANGER_DEATH, DESC_NO_GROUND_ON_FLY,
    DESC_QUEEN_MARRIAGE_RETRY, DESC_TIREDNESS_ADD, HOW_GOD_ANGER_DEATH, HOW_QUEEN_MARRIAGE_RETRY,
    HOW_TIREDNESS_ADD, NOTE_SPLIT_ICON, NOTE_TEMPLE_MISSION, SRC_MISSIONS, TEMPLE_MISSION_ROWS,
    TITLE_GOD_ANGER_DEATH, TITLE_QUEEN_MARRIAGE_RETRY, TITLE_TEMPLE_MISSION, TITLE_TIREDNESS_ADD)

__all__ = [
    "DESC_GIFTS", "DESC_GIFT_TEXTS", "DESC_GOD_ANGER_DEATH", "DESC_NO_GROUND_ON_FLY",
    "DESC_QUEEN_MARRIAGE_RETRY", "DESC_TIREDNESS_ADD", "DETAILS_GIFT_TABLES",
    "HOW_GOD_ANGER_DEATH", "HOW_QUEEN_MARRIAGE_RETRY", "HOW_TIREDNESS_ADD", "NOTE_SPLIT_ICON",
    "NOTE_TEMPLE_MISSION", "SRC_MISSIONS", "TEMPLE_MISSION_ROWS", "TITLE_GOD_ANGER_DEATH",
    "TITLE_QUEEN_MARRIAGE_RETRY", "TITLE_TEMPLE_MISSION", "TITLE_TIREDNESS_ADD",
    "details_codepatch", "details_cost_min", "details_gift_amounts", "details_temple",
    "details_temple_mission", "details_walls", "feature_details",
]
