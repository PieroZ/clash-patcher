"""Teksty, ktore program pokazuje czlowiekowi o samych znaleziskach.

    text.py     krotkie opisy: co dane ustawienie zmienia w grze
    details.py  szczegoly techniczne (HTML) do okienka pod ikona "i": offsety,
                instrukcje, zrodla informacji

Podzial jest celowy: przy polach w oknie programu maja byc tylko krotkie opisy,
a sciany szarego tekstu z offsetami siedza w okienkach "i".
"""
from clash_patcher.manual.details import (
    DETAILS_GIFT_TABLES, details_codepatch, details_cost_min, details_foot_recovery,
    details_gift_amounts, details_temple, details_temple_mission, details_tiredness_gain,
    details_walls, feature_details)
from clash_patcher.manual.text import (
    DESC_CAVALRY_SWAP, DESC_GIFT_TEXTS, DESC_GIFTS, DESC_GOD_ANGER_DEATH, DESC_NO_GROUND_ON_FLY,
    DESC_QUEEN_MARRIAGE_RETRY, DESC_TIREDNESS_ADD, HOW_CAVALRY_SWAP, HOW_GOD_ANGER_DEATH,
    HOW_QUEEN_MARRIAGE_RETRY, HOW_TIREDNESS_ADD, NOTE_FOOT_RECOVERY, NOTE_SPLIT_ICON,
    NOTE_TEMPLE_MISSION, NOTE_TIREDNESS_GAIN, SRC_MISSIONS, TEMPLE_MISSION_ROWS,
    TITLE_CAVALRY_SWAP, TITLE_FOOT_RECOVERY, TITLE_GOD_ANGER_DEATH, TITLE_QUEEN_MARRIAGE_RETRY,
    TITLE_TEMPLE_MISSION, TITLE_TIREDNESS_ADD, TITLE_TIREDNESS_GAIN)

__all__ = [
    "DESC_CAVALRY_SWAP", "DESC_GIFTS", "DESC_GIFT_TEXTS", "DESC_GOD_ANGER_DEATH",
    "DESC_NO_GROUND_ON_FLY", "DESC_QUEEN_MARRIAGE_RETRY", "DESC_TIREDNESS_ADD",
    "DETAILS_GIFT_TABLES", "HOW_CAVALRY_SWAP", "HOW_GOD_ANGER_DEATH", "HOW_QUEEN_MARRIAGE_RETRY",
    "HOW_TIREDNESS_ADD", "NOTE_FOOT_RECOVERY", "NOTE_SPLIT_ICON", "NOTE_TEMPLE_MISSION",
    "NOTE_TIREDNESS_GAIN", "SRC_MISSIONS", "TEMPLE_MISSION_ROWS", "TITLE_CAVALRY_SWAP",
    "TITLE_FOOT_RECOVERY", "TITLE_GOD_ANGER_DEATH", "TITLE_QUEEN_MARRIAGE_RETRY",
    "TITLE_TEMPLE_MISSION", "TITLE_TIREDNESS_ADD", "TITLE_TIREDNESS_GAIN",
    "details_codepatch", "details_cost_min", "details_foot_recovery", "details_gift_amounts",
    "details_temple", "details_temple_mission", "details_tiredness_gain", "details_walls",
    "feature_details",
]
