"""Teksty, ktore program pokazuje czlowiekowi o samych znaleziskach.

    text.py     krotkie opisy: co dane ustawienie zmienia w grze
    details.py  szczegoly techniczne (HTML) do okienka pod ikona "i": offsety,
                instrukcje, zrodla informacji

Podzial jest celowy: przy polach w oknie programu maja byc tylko krotkie opisy,
a sciany szarego tekstu z offsetami siedza w okienkach "i".
"""
from clash_patcher.manual.details import (
    DETAILS_GIFT_TABLES, details_codepatch, details_cost_min, details_foot_recovery,
    details_gift_amounts, details_queen_flight, details_queen_heir_sex, details_queen_interval,
    details_queen_mood, details_queen_retry, details_queen_strength, details_queen_texts,
    details_queen_value, details_queen_whim_costs, details_temple, details_temple_mission,
    details_tiredness_gain, details_walls, feature_details)
from clash_patcher.manual.text import (
    DESC_CAVALRY_SWAP, DESC_GIFT_TEXTS, DESC_GIFTS, DESC_GOD_ANGER_DEATH, DESC_NO_GROUND_ON_FLY,
    DESC_TIREDNESS_ADD, HOW_CAVALRY_SWAP, HOW_GOD_ANGER_DEATH, HOW_TIREDNESS_ADD, INTRO_QUEEN,
    NOTE_FOOT_RECOVERY, NOTE_QUEEN_FLIGHT, NOTE_QUEEN_HEIR_SEX, NOTE_QUEEN_INTERVAL_AI,
    NOTE_QUEEN_INTERVAL_WEDDING, NOTE_QUEEN_INTERVAL_WHIM, NOTE_QUEEN_MOOD, NOTE_QUEEN_MOOD_AI,
    NOTE_QUEEN_MOOD_HEIR, NOTE_QUEEN_MOOD_LEAVE, NOTE_QUEEN_MOOD_THRESHOLD,
    NOTE_QUEEN_MOOD_WEDDING, NOTE_QUEEN_MOOD_WHIMS, NOTE_QUEEN_PLAGUE, NOTE_QUEEN_RETRY,
    NOTE_QUEEN_STRENGTH, NOTE_QUEEN_TEXTS, NOTE_QUEEN_WHIM_COSTS, NOTE_SPLIT_ICON,
    NOTE_TEMPLE_MISSION, NOTE_TIREDNESS_GAIN, QUEEN_FLIGHT_OUTCOMES, QUEEN_TEXT_GROUP_TITLES,
    QUEEN_TEXT_ROW_LABELS, SRC_MISSIONS, TEMPLE_MISSION_ROWS, TITLE_CAVALRY_SWAP,
    TITLE_FOOT_RECOVERY, TITLE_GOD_ANGER_DEATH, TITLE_QUEEN_FLIGHT, TITLE_QUEEN_HEIR_SEX,
    TITLE_QUEEN_INTERVAL_AI, TITLE_QUEEN_INTERVAL_WEDDING, TITLE_QUEEN_INTERVAL_WHIM,
    TITLE_QUEEN_MOOD, TITLE_QUEEN_MOOD_HEIR, TITLE_QUEEN_MOOD_WEDDING, TITLE_QUEEN_PLAGUE,
    TITLE_QUEEN_RETRY, TITLE_QUEEN_STRENGTH, TITLE_QUEEN_TEXTS, TITLE_QUEEN_WHIM_COSTS,
    TITLE_TEMPLE_MISSION, TITLE_TIREDNESS_ADD, TITLE_TIREDNESS_GAIN)

__all__ = [
    "DESC_CAVALRY_SWAP", "DESC_GIFTS", "DESC_GIFT_TEXTS", "DESC_GOD_ANGER_DEATH",
    "DESC_NO_GROUND_ON_FLY", "DESC_TIREDNESS_ADD", "DETAILS_GIFT_TABLES", "HOW_CAVALRY_SWAP",
    "HOW_GOD_ANGER_DEATH", "HOW_TIREDNESS_ADD", "INTRO_QUEEN", "NOTE_FOOT_RECOVERY",
    "NOTE_QUEEN_FLIGHT", "NOTE_QUEEN_HEIR_SEX", "NOTE_QUEEN_INTERVAL_AI",
    "NOTE_QUEEN_INTERVAL_WEDDING", "NOTE_QUEEN_INTERVAL_WHIM", "NOTE_QUEEN_MOOD",
    "NOTE_QUEEN_MOOD_AI", "NOTE_QUEEN_MOOD_HEIR", "NOTE_QUEEN_MOOD_LEAVE",
    "NOTE_QUEEN_MOOD_THRESHOLD", "NOTE_QUEEN_MOOD_WEDDING", "NOTE_QUEEN_MOOD_WHIMS",
    "NOTE_QUEEN_PLAGUE", "NOTE_QUEEN_RETRY", "NOTE_QUEEN_STRENGTH", "NOTE_QUEEN_TEXTS",
    "NOTE_QUEEN_WHIM_COSTS", "NOTE_SPLIT_ICON", "NOTE_TEMPLE_MISSION", "NOTE_TIREDNESS_GAIN",
    "QUEEN_FLIGHT_OUTCOMES", "QUEEN_TEXT_GROUP_TITLES", "QUEEN_TEXT_ROW_LABELS", "SRC_MISSIONS",
    "TEMPLE_MISSION_ROWS", "TITLE_CAVALRY_SWAP", "TITLE_FOOT_RECOVERY", "TITLE_GOD_ANGER_DEATH",
    "TITLE_QUEEN_FLIGHT", "TITLE_QUEEN_HEIR_SEX", "TITLE_QUEEN_INTERVAL_AI",
    "TITLE_QUEEN_INTERVAL_WEDDING", "TITLE_QUEEN_INTERVAL_WHIM", "TITLE_QUEEN_MOOD",
    "TITLE_QUEEN_MOOD_HEIR", "TITLE_QUEEN_MOOD_WEDDING", "TITLE_QUEEN_PLAGUE",
    "TITLE_QUEEN_RETRY", "TITLE_QUEEN_STRENGTH", "TITLE_QUEEN_TEXTS", "TITLE_QUEEN_WHIM_COSTS",
    "TITLE_TEMPLE_MISSION", "TITLE_TIREDNESS_ADD", "TITLE_TIREDNESS_GAIN",
    "details_codepatch", "details_cost_min", "details_foot_recovery", "details_gift_amounts",
    "details_queen_flight", "details_queen_heir_sex", "details_queen_interval",
    "details_queen_mood", "details_queen_retry", "details_queen_strength", "details_queen_texts",
    "details_queen_value", "details_queen_whim_costs", "details_temple", "details_temple_mission",
    "details_tiredness_gain", "details_walls", "feature_details",
]
