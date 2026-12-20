"""Every formula in SPEC.md, against the three approved schools and edge cases."""
import ast
import unittest
from pathlib import Path

import formulas as f
import scoring_config as cfg
from tests.verified_values import EXPECTED, HISTORY, INPUTS, YEARS


class VerifiedSchools(unittest.TestCase):
    """FY2024 inputs typed in, every formula run, results compared."""

    def each_school(self):
        for unitid, given in INPUTS.items():
            with self.subTest(school=unitid):
                yield unitid, given, EXPECTED[unitid]

    def test_pre_01_fte(self):
        for _, g, e in self.each_school():
            self.assertEqual(f.fte_enrollment(*g["fte_parts"]), e["fte"])

    def test_pre_02_net_tuition(self):
        for _, g, _ in self.each_school():
            self.assertEqual(f.net_tuition_revenue(g["net_tuition"]), g["net_tuition"])

    def test_pre_03_draw_and_core_revenues(self):
        for _, g, e in self.each_school():
            draw, capped = f.endowment_draw_used(g["draw"], g["endowment_boy"])
            self.assertEqual((draw, capped), (e["draw_used"], False))
            self.assertEqual(f.core_revenues(g["revenues"], g["investment"], draw), e["core"])

    def test_pre_04_expendable_net_assets(self):
        for _, g, e in self.each_school():
            self.assertEqual(
                f.expendable_net_assets(g["expendable"], g["unrestricted"], g["temp_restricted"]),
                (e["expendable_used"], e["expendable_flag"]))

    def test_pre_05_endowment(self):
        for _, g, _ in self.each_school():
            self.assertEqual(f.endowment_value(g["endowment_eoy"], g["has_endowment"]), g["endowment_eoy"])

    def test_pre_06_system_reporting(self):
        for _, g, _ in self.each_school():
            self.assertFalse(f.is_system_reporting(g["expenses"], g["system_expenses"]))

    def test_met_01_tuition_dependence(self):
        for _, g, e in self.each_school():
            self.assertEqual(f.tuition_dependence(g["net_tuition"], e["core"]), e["met_01"])

    def test_met_02_endowment_per_fte(self):
        for _, g, e in self.each_school():
            self.assertEqual(f.endowment_per_fte(g["endowment_eoy"], e["fte"]), e["met_02"])

    def test_met_03_endowment_growth(self):
        for _, g, e in self.each_school():
            self.assertEqual(f.endowment_growth(g["endowment_boy"], g["endowment_eoy"]), e["met_03"])

    def test_met_04_enrollment_trend(self):
        for unitid, _, e in self.each_school():
            history = dict(zip(YEARS, HISTORY[unitid]["fte_enrollment"]))
            self.assertEqual(f.enrollment_trend(history, 2024), (e["met_04"], 4))

    def test_met_06_primary_reserve(self):
        for _, g, e in self.each_school():
            self.assertEqual(f.primary_reserve_ratio(e["expendable_used"], g["expenses"]), e["met_06"])

    def test_met_07_viability(self):
        for _, g, e in self.each_school():
            self.assertEqual(f.viability_ratio(e["expendable_used"], g["debt"]), e["met_07"])

    def test_met_08_core_margin(self):
        for _, g, e in self.each_school():
            self.assertEqual(f.operating_margin(e["core"], g["expenses"]), e["met_08"])

    def test_met_09_discount_rate(self):
        for _, g, e in self.each_school():
            self.assertEqual(f.tuition_discount_rate(g["net_tuition"], g["discount"]), e["met_09"])

    def test_all_in_margin(self):
        for _, g, e in self.each_school():
            self.assertEqual(f.operating_margin(g["revenues"], g["expenses"]), e["all_in"])

    def test_metric_scores(self):
        for _, g, e in self.each_school():
            got = {"MET-01": f.score_tuition_dependence(e["met_01"]),
                   "MET-07": f.score_viability(e["met_07"], e["expendable_used"], g["debt"])}
            for metric, key in (("MET-02", "met_02"), ("MET-04", "met_04"),
                                ("MET-06", "met_06"), ("MET-08", "met_08")):
                got[metric] = f.score_higher_is_better(metric, e[key])
            self.assertEqual(got, e["scores"])

    def test_composite_and_band(self):
        for _, _, e in self.each_school():
            self.assertEqual(f.composite_score(e["scores"]), (e["average"], e["composite"], 6))
            self.assertEqual(f.score_band(e["composite"]), e["band"])


class EdgeCases(unittest.TestCase):
    def test_ratios_are_null_not_zero(self):
        for numerator, denominator in ((5, 0), (5, None), (None, 5)):
            self.assertIsNone(f.ratio(numerator, denominator))
        self.assertEqual(f.ratio(0, 5), 0)
        self.assertIsNone(f.operating_margin(None, 5))
        self.assertIsNone(f.core_revenues(None, 1, 0))

    def test_fte_blank_parts(self):
        self.assertEqual(f.fte_enrollment(None, None, 652), 652)
        self.assertIsNone(f.fte_enrollment(None, None, None))

    def test_draw_cap(self):
        self.assertEqual(f.endowment_draw_used(-300, 1000), (200, True))
        self.assertEqual(f.endowment_draw_used(300, 1000), (200, True))
        self.assertEqual(f.endowment_draw_used(-200, 1000), (200, False), "exactly 20% is allowed")
        self.assertEqual(f.endowment_draw_used(None, 1000), (0, False))
        self.assertEqual(f.endowment_draw_used(-300, 0), (0, True))

    def test_expendable_net_assets(self):
        self.assertEqual(f.expendable_net_assets(0, 50, 10), (None, "EXPENDABLE_ZERO_SUSPECT"))
        self.assertEqual(f.expendable_net_assets(0, 0, 10), (0, None), "a believable zero is kept")
        self.assertEqual(f.expendable_net_assets(61, 50, 10), (60, "EXPENDABLE_CAPPED"))
        self.assertEqual(f.expendable_net_assets(60, 50, 10), (60, None))
        self.assertEqual(f.expendable_net_assets(-5, 50, 10), (-5, None), "negative is valid")
        self.assertEqual(f.expendable_net_assets(None, 50, 10), (None, None))

    def test_no_endowment_is_zero_but_blank_is_null(self):
        self.assertEqual(f.endowment_value(None, "2"), 0)
        self.assertIsNone(f.endowment_value(None, "1"))
        self.assertIsNone(f.endowment_value(None, None))

    def test_system_reporting_tolerance(self):
        self.assertTrue(f.is_system_reporting(89_917_232, 182_143_361))  # Indiana Wesleyan, FY2024
        self.assertTrue(f.is_system_reporting(98, 100))
        self.assertFalse(f.is_system_reporting(99, 100), "exactly 1% is allowed")
        self.assertFalse(f.is_system_reporting(100, None))

    def test_trend_uses_longest_span(self):
        self.assertEqual(f.enrollment_trend({2020: 100, 2021: 50, 2024: 110}, 2024), (0.1, 4))
        self.assertEqual(f.enrollment_trend({2021: 100, 2022: 50, 2024: 110}, 2024), (0.1, 3))
        self.assertEqual(f.enrollment_trend({2022: 100, 2023: 50, 2024: 110}, 2024), (0.1, 2))
        self.assertEqual(f.enrollment_trend({2023: 100, 2024: 110}, 2024), (None, None))
        self.assertEqual(f.enrollment_trend({2020: 100}, 2024), (None, None))

    def test_viability_with_no_debt(self):
        self.assertEqual(f.score_viability(None, 10, 0), 100)
        self.assertEqual(f.score_viability(None, 0, 0), 100)
        self.assertEqual(f.score_viability(None, -10, 0), 0)
        self.assertIsNone(f.score_viability(None, None, 0))
        self.assertIsNone(f.score_viability(None, 10, None))

    def test_structural_deficit(self):
        self.assertTrue(f.is_structural_deficit([-0.1, -0.1, -0.1]))
        self.assertFalse(f.is_structural_deficit([-0.1, 0.0, -0.1]))
        self.assertIsNone(f.is_structural_deficit([-0.1, None, -0.1]))


class Scoring(unittest.TestCase):
    def test_weights_sum_to_100(self):
        self.assertEqual(sum(cfg.WEIGHTS.values()), 100)

    def test_every_threshold(self):
        """Each limit in the SPEC.md scoring table, at and just past the edge."""
        for value, score in ((0.2999, 100), (0.30, 75), (0.4999, 75), (0.50, 60), (0.6499, 60),
                             (0.65, 40), (0.7999, 40), (0.80, 20), (0.8999, 20), (0.90, 5), (None, None)):
            self.assertEqual(f.score_tuition_dependence(value), score, value)
        table = {
            "MET-02": ((100_000, 100), (99_999, 75), (50_000, 75), (49_999, 50), (20_000, 50),
                       (19_999, 25), (5_000, 25), (4_999, 10), (0.01, 10), (0, 0), (None, None)),
            "MET-04": ((0.05, 100), (0.0499, 75), (-0.02, 75), (-0.0201, 50), (-0.10, 50),
                       (-0.1001, 25), (-0.20, 25), (-0.2001, 5), (None, None)),
            "MET-06": ((0.40, 100), (0.3999, 75), (0.20, 75), (0.1999, 50), (0.10, 50),
                       (0.0999, 25), (0, 25), (-0.0001, 0), (None, None)),
            "MET-07": ((1.25, 100), (1.2499, 75), (0.75, 75), (0.7499, 50), (0.40, 50),
                       (0.3999, 25), (0, 25), (-0.0001, 0), (None, None)),
            "MET-08": ((0.05, 100), (0.0499, 75), (0, 75), (-0.0001, 50), (-0.03, 50),
                       (-0.0301, 25), (-0.08, 25), (-0.0801, 5), (None, None)),
        }
        for metric, cases in table.items():
            for value, score in cases:
                self.assertEqual(f.score_higher_is_better(metric, value), score, (metric, value))

    def test_spec_worked_example_rounds_half_up(self):
        scores = {"MET-01": 40, "MET-02": 75, "MET-04": 50, "MET-06": 75, "MET-08": 75, "MET-07": 75}
        self.assertEqual(f.composite_score(scores), (66.5, 67, 6))
        self.assertEqual(f.score_band(67), "Adequate")

    def test_missing_metrics_rescale_weights(self):
        scores = dict.fromkeys(cfg.WEIGHTS)
        scores.update({"MET-01": 60, "MET-02": 50, "MET-08": 75})  # Capital, FY2020
        self.assertEqual(f.composite_score(scores), (63.3333, 63, 3))
        scores["MET-08"] = None
        self.assertEqual(f.composite_score(scores), (None, None, 2))
        self.assertIsNone(f.score_band(None))

    def test_band_edges(self):
        for composite, band in ((100, "Strong"), (75, "Strong"), (74, "Adequate"), (55, "Adequate"),
                                (54, "Below average"), (35, "Below average"), (34, "At risk"), (0, "At risk")):
            self.assertEqual(f.score_band(composite), band)

    def test_no_thresholds_in_formulas(self):
        """Decimal numbers belong in scoring_config.py."""
        source = (Path(f.__file__)).read_text(encoding="utf-8")
        found = {n.value for n in ast.walk(ast.parse(source))
                 if isinstance(n, ast.Constant) and isinstance(n.value, float) and n.value != 0}
        self.assertEqual(found, set())


if __name__ == "__main__":
    unittest.main()
