"""Small pieces of the converter (scripts/convert.py) that tidy what the season sheets export."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import datetime as dt  # noqa: E402

import openpyxl  # noqa: E402

from convert import clean_location, parse_athlete, parse_flat_game_stats  # noqa: E402


class Athlete(unittest.TestCase):
    def test_old_format(self):
        self.assertEqual(parse_athlete("1, Holton Reetz, SR"), ("1", "Holton Reetz", "SR"))

    def test_new_format_name_position_number(self):
        """Bound's copy-paste from Dec 2026: position stuck to the name, no class."""
        cases = {"Holton ReetzG #1": ("1", "Holton Reetz", ""),
                 "Alex FelchPG/G #4": ("4", "Alex Felch", ""),
                 "Arnold NicolaiF #24": ("24", "Arnold Nicolai", ""),
                 "Sam O'BrienC #33": ("33", "Sam O'Brien", ""),
                 "Max Langrehr #10": ("10", "Max Langrehr", "")}
        for who, want in cases.items():
            self.assertEqual(parse_athlete(who), want, who)


class FlatGameStats(unittest.TestCase):
    """2026-27 on: one "Game Stats" tab with a row per player per game."""

    def setUp(self):
        self.wb = openpyxl.Workbook()
        ws = self.wb.active
        ws.title = "2026-27 Game Stats"
        ws.append(["Opponent", "Date", "Athlete", "MIN", "FGMA", "3PMA", "FTMA", "ORB", "DRB", "RBD",
                   "AST", "STL", "BLK", "CHG", "TO", "FL", "PTS"])
        d1, d2 = dt.datetime(2026, 11, 30), dt.datetime(2026, 12, 3)
        # "6/14" shot cells come through as dates (June 14)
        ws.append(["Black River Falls", d1, "1, Holton Reetz, SR", 0, dt.datetime(2026, 6, 14),
                   dt.datetime(2026, 5, 10), "0/0", 1, 3, 4, 2, 1, 0, 0, 2, 1, 17])
        ws.append(["Black River Falls", d1, "3, Grant Anderson, JR", 0, "4/6", "1/2", "0/2",
                   0, 10, 10, 1, 1, 2, 0, 4, 3, 9])
        ws.append(["Arcadia", d2, "Holton ReetzG #1", 0, "2/5", "0/1", "2/2",
                   0, 1, 1, 0, 0, 0, 0, 1, 2, 6])
        ws.append([None] * 17)

    def test_groups_rows_by_date_and_takes_score_from_schedule(self):
        sched = {dt.date(2026, 11, 30): {"result": "L", "bangor_score": 71, "opp_score": 90,
                                          "opponent": "Black River Falls"}}
        games = parse_flat_game_stats("2026-27", self.wb, sched)
        self.assertEqual(sorted(games), [dt.date(2026, 11, 30), dt.date(2026, 12, 3)])
        g = games[dt.date(2026, 11, 30)]
        self.assertEqual((g["result"], g["bangor_score"], g["opp_score"]), ("L", 71, 90))
        self.assertEqual([p["name"] for p in g["players"]], ["Holton Reetz", "Grant Anderson"])
        reetz = g["players"][0]
        self.assertEqual((reetz["fgm"], reetz["fga"], reetz["tpm"], reetz["tpa"], reetz["pts"]), (6, 14, 5, 10, 17))
        # no Result yet: Bangor's points from the box score
        self.assertEqual(games[dt.date(2026, 12, 3)]["bangor_score"], 6)
        # new Athlete format: the class comes from the player's earlier game
        later = games[dt.date(2026, 12, 3)]["players"][0]
        self.assertEqual((later["number"], later["name"], later["class"]), ("1", "Holton Reetz", "SR"))

    def test_unreadable_athlete_is_skipped_not_left_nameless(self):
        self.wb.active.append(["Black River Falls", dt.datetime(2026, 11, 30), "#7", 0, "1/1", "0/0", "0/0",
                               0, 0, 0, 0, 0, 0, 0, 0, 0, 2])
        players = parse_flat_game_stats("2026-27", self.wb, {})[dt.date(2026, 11, 30)]["players"]
        self.assertTrue(all(p["name"] for p in players))
        self.assertEqual(len(players), 2)

    def test_skips_games_that_have_their_own_tab(self):
        games = parse_flat_game_stats("2026-27", self.wb, {}, skip={dt.date(2026, 11, 30)})
        self.assertEqual(list(games), [dt.date(2026, 12, 3)])


class CleanLocation(unittest.TestCase):
    def test_scheduling_export_gym_names(self):
        cases = {
            "Bangor High School High School Main Gym": "Bangor High School Main Gym",
            "Seneca High School Seneca High School Gym": "Seneca High School Gym",
            "Wonewoc-Center High School Highschool Gym": "Wonewoc-Center High School Gym",
            "Gale-Ettrick-Trempealeau High School North Gym - Rm 605": "Gale-Ettrick-Trempealeau High School North Gym",
            "De Soto High School (New) Gym": "De Soto High School Gym",
        }
        for raw, want in cases.items():
            self.assertEqual(clean_location(raw), want, raw)

    def test_leaves_clean_names_alone(self):
        for name in ("Bangor High School", "Royall High School New Gym", "Tiger Fieldhouse Main Court",
                     "Cashton Elementary School", "La Crosse Center", ""):
            self.assertEqual(clean_location(name), name)


if __name__ == "__main__":
    unittest.main()
