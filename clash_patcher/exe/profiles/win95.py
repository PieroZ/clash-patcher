"""Clash, wersja Windows (clash95.exe): adresy znalezisk."""
from clash_patcher.exe.cheats import CheatTable, cheat_entries
from clash_patcher.exe.codepatch import CodePatch, EntrenchBonus
from clash_patcher.exe.fields import (
    CostWithMinimum, Instr, TechTable, UnitByteSet, UnitDwordList)
from clash_patcher.exe.walls import WallTable
from clash_patcher.manual import (
    DESC_NO_GROUND_ON_FLY, NOTE_SPLIT_ICON, NOTE_TEMPLE_MISSION, TITLE_TEMPLE_MISSION,
    details_codepatch, details_cost_min, details_temple, details_temple_mission, details_walls)


WIN95 = {
    "name": "Clash: wersja Windows (clash95.exe)",
    "size": 1232384,
    "features": [
        UnitDwordList("temple", "Świątynia / miejsce kultu", 0x113F10, 5, Instr(0x3F17D, "BA"),
                      note="Losowana jest jedna z aktywnych pozycji (każda z równą szansą).",
                      details=details_temple),
        UnitDwordList("temple_mission", TITLE_TEMPLE_MISSION, 0x113F24, 7,
                      Instr(0x3F149, "BA"), note=NOTE_TEMPLE_MISSION,
                      details=details_temple_mission()),
        UnitDwordList("port", "Port", 0x115DA8, 12, Instr(0x42B09, "BA")),
        UnitByteSet("forge", "Wymaga kuźni", 0x113E80, 16),
        UnitByteSet("workshop", "Wymaga warsztatu", 0x113E90, 12),
        TechTable("tech", "Minimalny poziom zaawansowania", 0x110768),
        WallTable("walls", "Mury: koszt i czas rozbudowy",
                  note="W tej wersji gry program sam odnajduje tabelę murów w pliku.",
                  details=details_walls),
        CostWithMinimum("ap_split", "Dzielenie oddziału / przenoszenie części jednostek",
                        Instr(0x225EF, "806808"),
                        [Instr(0x22398, "83F8"), Instr(0x223D0, "83F8"),
                         Instr(0x22AC7, "83F8")],  # kolor krzyzyka na ikonce jednostki (dolny pasek)
                        clamped=False, note=NOTE_SPLIT_ICON,
                        details=details_cost_min),
        CostWithMinimum("ap_join", "Dołączenie całego oddziału do innego",
                        Instr(0x22141, "BA"), [Instr(0x22124, "83F8")], clamped=True,
                        note="Tej samej funkcji gra używa przy budowaniu armii na starcie scenariusza, "
                             "dlatego koszt łączenia odejmuje PA także jednostkom startowym.",
                        details=details_cost_min),
        EntrenchBonus("entrench", "Premia do obrony za okopanie", [
            # add ebx, N ; jmp short +16h
            (0x105DC, "8D149D00000000 01DA C1E206 89D0 C1FA1F C1E208 1BC2 C1F808 89C3", "83C3NN EB16"),
        ]),
        CodePatch("no_ground_on_fly", "Naziemne nie dołączają do latających nad niedostępnym terenem", [
            (0x22076, "85DB0F859D000000", "E8756C0C00909090"),      # dolaczanie do oddzialu: start scenariusza
            (0x2211B, "8B442408E8ECD2FEFF", "E8706B0C0090909090"),  # dolaczanie do oddzialu: sprawdzenie
            (0x223C9, "89E0E840D0FEFF", "E8F2680C009090"),          # przenoszenie do sasiada
            (0xE8C20, None,
             "515253565783EC6089D689DF89C289E0E8EBA0F2FF69C6780500006BCF0E01C80305E402520066837804FF74"
             "070FB644241DEB270FB708833D6C55520000740F5189F089FAE806ABF3FF5985C0750C8B0C8D6C4552000FB6"
             "440C1E83C4605F5E5B5A59C3000000000000000000000000530FBF55000FBF5D028B442410E87EFFFFFF5B85"
             "C0750483C8FFC38B44240CE95C67F2FF000000000000000000000000538D4424088B9424EC0200008B9C24E8"
             "020000E848FFFFFF5B85C0750483C8FFC38D442404E92667F2FF00000000000085DB741183C4048B442408E8"
             "1067F2FFE91F94F3FFC3"),
        ], description=DESC_NO_GROUND_ON_FLY, details=details_codepatch(
            'Nowy kod leży w wolnym miejscu na końcu sekcji kodu AUTO '
            '(<code>0xE8C20</code> w pliku, adres <code>0x4E9820</code> w pamięci gry).')),
        CheatTable("cheats", "Kody", cheat_entries([
            (0xFDA3A, 6), (0xFDA41, 10), (0xFDA4C, 10), (0xFDA57, 7), (0xFDA5F, 10),
            (0xFDA6A, 12), (0xFDA77, 15), (0xFDA87, 7), (0xFDA8F, 8), (0xFDA98, 4), (0xFDA9D, 4)])),
    ],
}
