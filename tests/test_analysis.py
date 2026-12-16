"""Проверки основных расчётов на небольших контролируемых данных."""

import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from analysis import (  # noqa: E402
    calculate_average_by_category,
    calculate_average_by_year,
    calculate_average_rating,
    calculate_mean_absolute_deviation,
    create_charts,
    find_top_category,
    save_answers,
    to_float,
)
from load_data import load_movies  # noqa: E402


class AnalysisTests(unittest.TestCase):
    def test_real_dataset_loads_without_missing_analysis_values(self):
        rows = load_movies()
        self.assertEqual(len(rows), 5562)
        for row in rows:
            self.assertTrue(row["Movie_Title"].strip())
            self.assertTrue(row["Year"].strip())
            self.assertTrue(row["Rating"].strip())
            self.assertTrue(row["Runtime(Mins)"].strip())
            self.assertTrue(row["main_genre"].strip())

    def test_required_results_match_dataset(self):
        rows = load_movies()
        overall = calculate_average_rating(rows)
        genres = calculate_average_by_category(rows, "main_genre", "Rating")
        self.assertEqual(len(rows), 5562)
        self.assertAlmostEqual(overall, 6.756, places=3)
        self.assertEqual(find_top_category(genres)[0], "Western")
        self.assertAlmostEqual(genres["Western"], 8.125, places=3)
        self.assertAlmostEqual(genres["Action"], 6.530, places=3)
        self.assertAlmostEqual(genres["Comedy"], 6.543, places=3)
        self.assertAlmostEqual(
            calculate_mean_absolute_deviation(rows, overall), 0.727, places=3
        )

    def test_year_grouping(self):
        rows = [
            {"Year": "2000", "Rating": "6"},
            {"Year": "2000", "Rating": "8"},
            {"Year": "2001", "Rating": "7"},
        ]
        self.assertEqual(calculate_average_by_year(rows), {2000: 7.0, 2001: 7.0})

    def test_invalid_numeric_value_has_clear_error(self):
        with self.assertRaisesRegex(ValueError, "Rating"):
            to_float("", "Rating")

    def test_empty_average_is_rejected(self):
        with self.assertRaises(ValueError):
            calculate_average_rating([])

    def test_charts_and_answers_are_written(self):
        rows = [
            {"Year": "2000", "Rating": "6", "Runtime(Mins)": "90",
             "main_genre": "Drama"},
            {"Year": "2001", "Rating": "8", "Runtime(Mins)": "110",
             "main_genre": "Comedy"},
        ]
        yearly = {2000: 6.0, 2001: 8.0}
        genres = {"Drama": 6.0, "Comedy": 8.0}
        with TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            with patch("analysis.CHARTS_DIR", temp_path / "charts"), \
                    patch("analysis.RESULTS_DIR", temp_path / "results"), \
                    patch("analysis.ANSWERS_PATH", temp_path / "results" / "answers.txt"):
                create_charts(
                    rows, np.array([6.0, 8.0]), np.array([90.0, 110.0]),
                    yearly, genres,
                )
                save_answers(rows, 7.0, ("Drama", 6.0), yearly,
                             (6.0, 8.0), 1.0)
            self.assertEqual(len(list((temp_path / "charts").glob("*.png"))), 4)
            answers = (temp_path / "results" / "answers.txt").read_text(
                encoding="utf-8"
            )
            self.assertIn("Строк в файле: 2", answers)
            self.assertIn("2000: 6.000", answers)


if __name__ == "__main__":
    unittest.main()
