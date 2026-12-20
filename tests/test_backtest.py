"""Checks the back-test rules and that the published numbers match a fresh run."""
import unittest
from datetime import date

import backtest as b
from build_database import DEFAULT_DB, PROJECT


class Rules(unittest.TestCase):
    def test_dates(self):
        self.assertEqual(b.closure_date("05/10/2024"), date(2024, 5, 10))
        for blank in ("-2", "", "00/00/0000"):
            self.assertIsNone(b.closure_date(blank))
        self.assertEqual(b.year_end("062023"), date(2023, 6, 30))
        self.assertEqual(b.year_end("022024"), date(2024, 2, 29))
        self.assertIsNone(b.year_end("-2"))

    def test_the_year_scored_ended_a_full_year_before_closing(self):
        ends = {2021: date(2021, 6, 30), 2022: date(2022, 6, 30), 2023: date(2023, 6, 30)}
        self.assertEqual(b.year_to_score(ends, date(2024, 6, 30)), 2023)
        self.assertEqual(b.year_to_score(ends, date(2024, 6, 29)), 2022)
        self.assertIsNone(b.year_to_score(ends, date(2022, 1, 1)))
        self.assertEqual(b.a_year_before(date(2024, 2, 29)), date(2023, 2, 28))

    def test_chance_of_result(self):
        closed = [dict(year=2022, band="At risk")]
        still_open = [dict(year=2022, band="Strong")] * 3
        self.assertAlmostEqual(b.chance_of_result(closed, still_open), 0.25)


@unittest.skipUnless(DEFAULT_DB.exists(), "full database has not been built")
class PublishedNumbers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = b.run()
        cls.closed = cls.result["closed"]
        cls.report = (PROJECT / "BACKTEST.md").read_text(encoding="utf-8")
        cls.page = (PROJECT / "dashboard" / "methodology.py").read_text(encoding="utf-8")

    def low(self, rows):
        return sum(r["band"] in b.LOW for r in rows), len(rows)

    def test_headline(self):
        hits, total = self.low(self.closed)
        matched = b.matched_shares(self.closed, self.result["open"])
        open_low = matched["Below average"] + matched["At risk"]
        self.assertIn(f"**{hits} of the {total} private colleges that closed ({hits / total:.0%})", self.report)
        self.assertIn(f"versus {open_low:.0%} of schools that stayed open", self.report)
        self.assertIn(f"**{hits} of {total} closed colleges ({hits / total:.0%})", self.page)
        self.assertIn(f"compared with {open_low:.0%} of colleges", self.page)

    def test_chain_and_later_closures(self):
        hits, total = self.low([r for r in self.closed if r["name"] not in b.CHAIN])
        rates = b.closed_after_rating(self.result, b.load()[2])
        for text in (self.report, self.page):
            self.assertIn(f"{hits} of {total} ({hits / total:.0%})", text)
            self.assertIn(str(rates[True][1]), text)
            self.assertIn(f"{rates[True][0]} (", text)

    def test_every_school_is_listed(self):
        for r in self.closed + self.result["merged"]:
            with self.subTest(r["name"]):
                self.assertIn(f"| FY{r['year']} |", next(
                    line for line in self.report.splitlines()
                    if line.startswith(f"| {r['name']} | {r['state']} |") and f"| {r['score']} | {r['band']} |" in line))


if __name__ == "__main__":
    unittest.main()
