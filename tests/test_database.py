"""The built database, against the source CSVs and the approved results.

Needs highered_health.db: run build_database.py first.
"""
import itertools
import sqlite3
import unittest

import build_database as b
from tests.verified_values import (BANDS_2024, DRAW_CAPPED_BY_YEAR, EXPECTED, FLAG_COUNTS_2024,
                                   HISTORY, YEARS)


class DatabaseCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not b.DEFAULT_DB.exists():
            raise unittest.SkipTest("Run build_database.py first")
        cls.db = sqlite3.connect(f"{b.DEFAULT_DB.as_uri()}?mode=ro", uri=True)

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def one(self, sql, *args):
        return self.db.execute(sql, args).fetchone()[0]

    def pairs(self, sql, *args):
        return dict(self.db.execute(sql, args).fetchall())


class RawLayer(DatabaseCase):
    def test_every_csv_is_unchanged(self):
        """Every value in every CSV equals the value in its raw table, in order."""
        files = sorted(b.DEFAULT_DATA.rglob("*.csv"))
        recorded = {r[0]: r[1:] for r in self.db.execute("SELECT file, table_name, sha256 FROM raw_files")}
        self.assertEqual(set(recorded), {str(p.relative_to(b.DEFAULT_DATA)) for p in files})
        checked = set()
        for path in files:
            table, digest = recorded[str(path.relative_to(b.DEFAULT_DATA))]
            with self.subTest(file=path.name):
                header, rows, now = b.read_csv(path)
                self.assertEqual(digest, now, "the CSV changed since the build")
                if table in checked:  # an identical copy, loaded once
                    continue
                checked.add(table)
                cursor = self.db.execute(f'SELECT * FROM "{table}" ORDER BY rowid')
                self.assertEqual([c[0] for c in cursor.description], b.unique_names(header))
                same = all(stored == tuple(row) for stored, row in itertools.zip_longest(cursor, rows, fillvalue=()))
                self.assertTrue(same, f"{table} does not match {path.name}")


class CanonicalLayer(DatabaseCase):
    def test_scope(self):
        counts = self.pairs("SELECT fiscal_year, COUNT(*) FROM institution_year GROUP BY 1")
        self.assertEqual(counts, dict(zip(YEARS, (1659, 1636, 1644, 1623, 1599))))
        finance = self.pairs("SELECT fiscal_year, SUM(has_finance_data) FROM institution_year GROUP BY 1")
        self.assertEqual(finance, dict(zip(YEARS, (1591, 1580, 1577, 1563, 1546))))
        self.assertEqual(self.one("""SELECT COUNT(*) FROM institution_year
            WHERE control <> 2 OR level <> 1 OR degree_granting <> 1 OR active_flag <> 1"""), 0)

    def test_one_row_per_school_and_year_in_every_layer(self):
        rows = self.one("SELECT COUNT(*) FROM institution_year")
        for table in ("metrics", "scores"):
            self.assertEqual(self.one(f"SELECT COUNT(*) FROM {table} JOIN institution_year "
                                      "USING (unitid, fiscal_year)"), rows)

    def test_carnegie_2024_value_is_used_for_all_years(self):
        for unitid, code in ((203535, 22), (201548, 17), (206525, 22)):
            got = self.db.execute("""SELECT DISTINCT carnegie_institutional_classification
                                     FROM institution_year WHERE unitid = ?""", (unitid,)).fetchall()
            self.assertEqual(got, [(code,)])

    def test_fall_headcount_matches_college_navigator(self):
        got = self.pairs("""SELECT unitid, fall_total_headcount FROM institution_year
                            WHERE fiscal_year = 2024 AND unitid IN (203535, 201548, 206525)""")
        self.assertEqual(got, {203535: 2249, 201548: 2263, 206525: 1285})


class VerifiedSchools(DatabaseCase):
    def test_five_year_history(self):
        for unitid, columns in HISTORY.items():
            for column, expected in columns.items():
                table = "scores" if column in ("composite_score", "band") else "metrics"
                with self.subTest(school=unitid, column=column):
                    got = [r[0] for r in self.db.execute(
                        f"SELECT {column} FROM {table} WHERE unitid = ? ORDER BY fiscal_year", (unitid,))]
                    self.assertEqual(got, list(expected))

    def test_2024_scores_and_flags(self):
        for unitid, e in EXPECTED.items():
            with self.subTest(school=unitid):
                row = self.db.execute("""SELECT score_tuition_dependence, score_endowment_per_fte,
                    score_enrollment_trend, score_primary_reserve, score_viability, score_core_margin,
                    weighted_average, composite_score, band, is_partial, status
                    FROM scores WHERE unitid = ? AND fiscal_year = 2024""", (unitid,)).fetchone()
                self.assertEqual(row, (*e["scores"].values(), e["average"], e["composite"], e["band"],
                                       0, "COMPLETE"))
                flags = {r[0] for r in self.db.execute(
                    "SELECT flag FROM flags WHERE unitid = ? AND fiscal_year = 2024", (unitid,))}
                self.assertEqual(flags, e["flags"])


class AllSchools(DatabaseCase):
    def test_2024_flag_counts_match_verification(self):
        # V6 counted schools with finance data. The database also keeps in-scope
        # schools without it, which can still raise enrollment flags.
        got = self.pairs("""SELECT flag, COUNT(*) FROM flags JOIN institution_year
            USING (unitid, fiscal_year) WHERE fiscal_year = 2024 AND has_finance_data = 1 GROUP BY 1""")
        for flag, count in FLAG_COUNTS_2024.items():
            self.assertEqual(got.get(flag, 0), count, flag)

    def test_draw_capped_by_year(self):
        got = self.pairs("SELECT fiscal_year, COUNT(*) FROM flags WHERE flag = 'DRAW_CAPPED' GROUP BY 1")
        self.assertEqual(got, dict(zip(YEARS, DRAW_CAPPED_BY_YEAR)))

    def test_2024_bands(self):
        got = self.pairs("""SELECT band, COUNT(*) FROM scores WHERE fiscal_year = 2024
                            AND band IS NOT NULL GROUP BY 1""")
        self.assertEqual(got, BANDS_2024)

    def test_2020_and_2021_composites_are_all_partial(self):
        got = self.db.execute("""SELECT DISTINCT is_partial, status FROM scores
            WHERE fiscal_year IN (2020, 2021) AND composite_score IS NOT NULL""").fetchall()
        self.assertEqual(got, [(1, "PARTIAL_SCORE")])
        self.assertGreater(self.one("SELECT COUNT(*) FROM scores WHERE fiscal_year = 2024 AND is_partial = 0"), 0)

    def test_partial_means_a_metric_is_missing(self):
        self.assertEqual(self.one("""SELECT COUNT(*) FROM scores WHERE composite_score IS NOT NULL
                                     AND is_partial <> (metrics_available < 6)"""), 0)

    def test_status_agrees_with_composite(self):
        got = set(self.db.execute("SELECT DISTINCT status, composite_score IS NOT NULL FROM scores"))
        self.assertEqual(got, {("COMPLETE", 1), ("PARTIAL_SCORE", 1),
                               ("INSUFFICIENT_DATA_FOR_SCORE", 0), ("SYSTEM_REPORTING", 0)})


if __name__ == "__main__":
    unittest.main()
