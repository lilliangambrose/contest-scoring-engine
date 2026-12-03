import csv
import io
import unittest
from decimal import Decimal
from pathlib import Path

from scoring import ScoreError, rank_entries, read_scores, write_results


def rank_text(rows):
    text = "entry_id,title,judge_id,score\n" + rows
    return rank_entries(read_scores(io.StringIO(text)))


class ScoringTests(unittest.TestCase):
    def test_sample_results(self):
        examples = Path(__file__).resolve().parents[1] / "examples"

        with (examples / "scores.csv").open(newline="") as source:
            results = rank_entries(read_scores(source))

        output = io.StringIO()
        write_results(results, output)

        expected = (
            "rank,entry_id,title,judge_count,total,average\n"
            "1,E101,Morning Light,3,27.00,9.00\n"
            "2,E102,City Rain,3,25.00,8.33\n"
            "2,E103,Quiet Roads,3,25.00,8.33\n"
            "4,E104,Blue Hour,3,22.50,7.50\n"
        )

        self.assertEqual(output.getvalue(), expected)

    def test_first_place_tie(self):
        results = rank_text(
            "A,Alpha,J1,9\n"
            "B,Beta,J1,9\n"
            "C,Gamma,J1,8\n"
        )

        self.assertEqual([r.rank for r in results], [1, 1, 3])

    def test_input_order(self):
        rows = [
            "B,Beta,J1,9\n",
            "A,Alpha,J1,9\n",
            "C,Gamma,J1,8\n",
        ]

        self.assertEqual(
            rank_text("".join(rows)),
            rank_text("".join(reversed(rows))),
        )

    def test_decimal_totals(self):
        results = rank_text(
            "A,Alpha,J1,0.10\n"
            "A,Alpha,J2,0.20\n"
            "B,Beta,J1,0.15\n"
            "B,Beta,J2,0.15\n"
        )

        self.assertEqual(
            [r.total for r in results],
            [Decimal("0.30"), Decimal("0.30")],
        )
        self.assertEqual([r.rank for r in results], [1, 1])

    def test_boundaries_and_quoted_titles(self):
        results = rank_text(
            'A,"Light, Shadow",J1,10\n'
            "B,Zero,J1,0\n"
        )

        self.assertEqual(results[0].title, "Light, Shadow")

        output = io.StringIO()
        write_results(results, output)

        rows = list(csv.reader(io.StringIO(output.getvalue())))
        self.assertEqual(rows[1][2], "Light, Shadow")

    def test_invalid_scores(self):
        values = (
            "-1", "10.01", "NaN", "Infinity",
            "1.001", "text", "",
        )

        for value in values:
            with self.subTest(value=value):
                with self.assertRaises(ScoreError):
                    rank_text(f"A,Alpha,J1,{value}\n")

    def test_judge_panels(self):
        cases = (
            "A,Alpha,J1,8\nA,Alpha,J2,9\nB,Beta,J1,8\n",
            "A,Alpha,J1,8\nB,Beta,J2,8\n",
        )

        for rows in cases:
            with self.subTest(rows=rows):
                with self.assertRaises(ScoreError):
                    rank_text(rows)

    def test_duplicate_judges_and_titles(self):
        cases = (
            "A,Alpha,J1,8\nA,Alpha,J1,9\n",
            "A,Alpha,J1,8\nA,Other,J2,9\n",
        )

        for rows in cases:
            with self.subTest(rows=rows):
                with self.assertRaises(ScoreError):
                    rank_text(rows)

    def test_empty_inputs(self):
        cases = (
            "",
            " ,Alpha,J1,8\n",
            "A, ,J1,8\n",
            "A,Alpha, ,8\n",
        )

        for rows in cases:
            with self.subTest(rows=rows):
                with self.assertRaises(ScoreError):
                    rank_text(rows)

    def test_csv_format(self):
        cases = (
            "",
            "entry_id,score\nA,8\n",
            "entry_id,title,judge_id,score\nA,Alpha,J1\n",
            "entry_id,title,judge_id,score\nA,Alpha,J1,8,extra\n",
        )

        for text in cases:
            with self.subTest(text=text):
                with self.assertRaises(ScoreError):
                    read_scores(io.StringIO(text))

    def test_rounded_averages(self):
        results = rank_text(
            "A,Alpha,J1,8\n"
            "A,Alpha,J2,8\n"
            "A,Alpha,J3,8.01\n"
            "B,Beta,J1,8\n"
            "B,Beta,J2,8\n"
            "B,Beta,J3,8\n"
        )

        output = io.StringIO()
        write_results(results, output)
        rows = list(csv.DictReader(io.StringIO(output.getvalue())))

        self.assertEqual(
            [r["average"] for r in rows],
            ["8.00", "8.00"],
        )
        self.assertEqual([r["rank"] for r in rows], ["1", "2"])

    def test_half_up_rounding(self):
        results = rank_text(
            "A,Alpha,J1,8\n"
            "A,Alpha,J2,8.01\n"
        )

        output = io.StringIO()
        write_results(results, output)
        rows = list(csv.DictReader(io.StringIO(output.getvalue())))

        self.assertEqual(rows[0]["average"], "8.01")


if __name__ == "__main__":
    unittest.main()
