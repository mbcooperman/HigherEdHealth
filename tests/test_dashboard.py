"""Runs every dashboard page. Skipped without Streamlit or dashboard.db."""
import sqlite3
import unittest

from build_database import DASHBOARD_DB, DASHBOARD_TABLES, DEFAULT_DB, PROJECT

try:
    from streamlit.testing.v1 import AppTest
    from dashboard import common
except ImportError:
    AppTest = None

KENYON, WITTENBERG = 203535, 206525


def rows(sql, params=(), path=DASHBOARD_DB):
    db = sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)
    try:
        return db.execute(sql, params).fetchall()
    finally:
        db.close()


@unittest.skipUnless(DASHBOARD_DB.exists(), "dashboard.db has not been built")
class DashboardDatabase(unittest.TestCase):
    def test_only_the_dashboard_tables(self):
        found = {name for name, in rows("SELECT name FROM sqlite_master WHERE type = 'table'")}
        self.assertEqual(found, set(DASHBOARD_TABLES))

    @unittest.skipUnless(DEFAULT_DB.exists(), "full database has not been built")
    def test_tables_match_the_full_database(self):
        for table in DASHBOARD_TABLES:
            sql = f"SELECT * FROM {table} ORDER BY unitid, fiscal_year" + (", flag" if table == "flags" else "")
            with self.subTest(table):
                self.assertTrue(rows(sql) == rows(sql, path=DEFAULT_DB), "tables differ")


@unittest.skipUnless(AppTest and DASHBOARD_DB.exists(), "needs Streamlit and dashboard.db")
class Pages(unittest.TestCase):
    def open(self, unitid=None, year=None, page=None):
        app = AppTest.from_file(str(PROJECT / "app.py"), default_timeout=60)
        if unitid:
            app.session_state["open_school"], app.session_state["open_year"] = unitid, year
        app.run()
        if page:
            app.switch_page(f"dashboard/{page}.py").run()
        self.assertEqual([e.value for e in app.exception], [])
        return app

    def text(self, app):
        return " ".join(e.value for kind in (app.markdown, app.info, app.warning, app.caption) for e in kind)

    def test_scored_school(self):
        text = self.text(self.open(KENYON, 2024))
        self.assertIn(">93</div>", text)
        self.assertIn("Strong", text)
        self.assertIn("provisional", text)
        self.assertNotIn("**Partial score.**", text)

    def test_context_metrics_are_shown(self):
        shown = {m.label: m.value for m in self.open(WITTENBERG, 2024).metric}
        self.assertEqual(shown["Tuition discount rate"], "69.5%")

    def test_partial_year_is_marked_with_its_reason(self):
        text = self.text(self.open(WITTENBERG, 2021))
        self.assertIn("dashed", text)
        self.assertIn("**Partial score.** It leaves out enrollment trend", text)

    def test_every_kind_of_unscored_school_explains_why(self):
        for where, expected in (("s.status = 'SYSTEM_REPORTING'", "multi-campus system"),
                                ("i.has_finance_data = 0", "no finance data"),
                                ("i.has_finance_data = 1 AND s.status = 'INSUFFICIENT_DATA_FOR_SCORE'",
                                 "metrics could be calculated")):
            school, year = rows(f"""SELECT unitid, fiscal_year FROM scores s JOIN institution_year i
                                    USING (unitid, fiscal_year) WHERE {where} ORDER BY 1, 2 LIMIT 1""")[0]
            with self.subTest(where):
                app = self.open(school, year)
                self.assertEqual(len(app.warning), 1)
                self.assertIn(expected, app.warning[0].value)
                self.assertNotIn("Composite score</div>", self.text(app))

    def test_every_flag_has_an_explanation(self):
        raised = {flag for flag, in rows("SELECT DISTINCT flag FROM flags")}
        self.assertEqual(raised - set(common.FLAG_TEXT) - common.STATUS_FLAGS, set())

    def test_rankings(self):
        app = self.open(page="rankings")
        scored = rows("""SELECT i.institution_name, s.weighted_average, m.fte_enrollment
                         FROM scores s JOIN metrics m USING (unitid, fiscal_year)
                         JOIN institution_year i USING (unitid, fiscal_year)
                         WHERE fiscal_year = 2024 AND s.composite_score IS NOT NULL
                         ORDER BY s.weighted_average DESC, i.institution_name""")
        large = [name for name, _, fte in scored if fte is not None and fte >= 500]
        self.assertTrue(app.toggle[0].value)
        self.assertEqual(app.dataframe[0].value.School.tolist(), large)

        app.toggle[0].set_value(False).run()
        self.assertEqual(app.dataframe[0].value.School.tolist(), [name for name, _, _ in scored])

        app.multiselect[0].set_value(["OH"])
        app.multiselect[1].set_value(["At risk"])
        app.selectbox[1].set_value("Tuition dependence")
        app.selectbox[2].set_value("Best first").run()
        self.assertEqual([e.value for e in app.exception], [])
        shown = app.dataframe[0].value
        self.assertEqual(set(shown.State), {"OH"})
        self.assertEqual(set(shown.Band), {"At risk"})
        self.assertTrue(shown["Tuition dependence"].dropna().is_monotonic_increasing)

    def test_metrics_sort_by_score_then_value(self):
        app = self.open(page="rankings")
        app.toggle[0].set_value(False).run()
        for metric in common.METRICS:
            for order in ("Best first", "Worst first"):
                with self.subTest(metric["label"], order=order):
                    app.selectbox[1].set_value(metric["label"])
                    app.selectbox[2].set_value(order).run()
                    worst, value = order == "Worst first", f"m.{metric['value']}"
                    value_up = worst != (metric["better"] == "Lower")
                    expected = rows(f"""SELECT i.institution_name FROM scores s JOIN metrics m USING (unitid, fiscal_year)
                        JOIN institution_year i USING (unitid, fiscal_year)
                        WHERE fiscal_year = 2024 AND s.composite_score IS NOT NULL
                        ORDER BY s.{metric['score']} {'ASC' if worst else 'DESC'} NULLS LAST,
                                 {value} {'ASC' if value_up else 'DESC'} NULLS LAST, i.institution_name""")
                    self.assertEqual(app.dataframe[0].value.School.tolist(), [name for name, in expected])

    def test_extreme_ratios_are_shown_as_ten_plus(self):
        self.assertEqual(common.show(119_767.02, "ratio"), "10+")
        self.assertEqual(common.show(10.0, "ratio"), "10.00")
        self.assertEqual(common.show(-91.0861, "ratio"), "−91.09")
        self.assertEqual(common.show(12.5, "percent"), "1,250.0%")

    def test_rankings_for_a_partial_year(self):
        app = self.open(page="rankings")
        app.selectbox[0].set_value(2020).run()
        self.assertEqual([e.value for e in app.exception], [])
        self.assertIn("All FY2020 scores are partial", app.info[0].value)
        self.assertEqual(set(app.dataframe[0].value["Score type"]), {"Partial"})

    def test_methodology(self):
        text = self.text(self.open(page="methodology"))
        for metric in common.METRICS:
            self.assertIn(f"{metric['label']} ({metric['weight']}%)", text)
        self.assertIn("provisional release", text)


if __name__ == "__main__":
    unittest.main()
