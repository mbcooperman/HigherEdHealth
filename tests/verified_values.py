"""Inputs and results for the three schools approved in VERIFICATION.md (V5).

Typed in from that report, not read from the pipeline. If one of these has to
change, the spec changed: update SPEC.md and VERIFICATION.md first.
"""
YEARS = (2020, 2021, 2022, 2023, 2024)

KENYON, CAPITAL, WITTENBERG = 203535, 201548, 206525

# FY2024 inputs, as reported to IPEDS
INPUTS = {
    KENYON: dict(
        net_tuition=65_559_051, discount=59_908_950, revenues=243_454_854, investment=82_360_072,
        draw=-25_805_675, expenses=146_504_274, system_expenses=146_504_274,
        expendable=394_455_013, unrestricted=429_848_959, temp_restricted=197_363_759,
        debt=260_303_093, endowment_boy=560_253_833, endowment_eoy=626_603_453,
        fte_parts=(2002, None, None), has_endowment="1"),
    CAPITAL: dict(
        net_tuition=39_778_769, discount=50_624_592, revenues=75_316_787, investment=14_878_694,
        draw=-5_161_766, expenses=79_268_413, system_expenses=79_268_413,
        expendable=174_614_633, unrestricted=96_487_489, temp_restricted=45_779_478,
        debt=38_227_073, endowment_boy=131_105_139, endowment_eoy=140_653_264,
        fte_parts=(1742, 180, 526), has_endowment="1"),
    WITTENBERG: dict(
        net_tuition=16_616_744, discount=37_942_018, revenues=41_907_071, investment=7_898_868,
        draw=-16_354_739, expenses=57_352_587, system_expenses=57_352_587,
        expendable=472_074, unrestricted=29_745_548, temp_restricted=20_060_305,
        debt=37_696_067, endowment_boy=102_600_222, endowment_eoy=96_621_956,
        fte_parts=(1314, 29, None), has_endowment="1"),
}

# FY2024 results
EXPECTED = {
    KENYON: dict(
        fte=2002, draw_used=25_805_675, core=186_900_457, expendable_used=394_455_013, expendable_flag=None,
        met_01=0.3508, met_02=312_988.7378, met_03=0.1184, met_04=0.0325, met_06=2.6924,
        met_07=1.5154, met_08=0.2161, met_09=0.4775, all_in=0.3982,
        scores={"MET-01": 75, "MET-02": 100, "MET-04": 75, "MET-06": 100, "MET-07": 100, "MET-08": 100},
        average=92.50, composite=93, band="Strong", flags=set()),
    CAPITAL: dict(
        fte=2448, draw_used=5_161_766, core=65_599_859, expendable_used=142_266_967,
        expendable_flag="EXPENDABLE_CAPPED",
        met_01=0.6064, met_02=57_456.3987, met_03=0.0728, met_04=-0.2766, met_06=1.7947,
        met_07=3.7216, met_08=-0.2084, met_09=0.5600, all_in=-0.0525,
        scores={"MET-01": 60, "MET-02": 75, "MET-04": 5, "MET-06": 100, "MET-07": 100, "MET-08": 5},
        average=54.25, composite=54, band="Below average",
        flags={"SEVERE_OPERATING_DEFICIT", "SEVERE_ENROLLMENT_DECLINE", "EXPENDABLE_CAPPED"}),
    WITTENBERG: dict(
        fte=1343, draw_used=16_354_739, core=50_362_942, expendable_used=472_074, expendable_flag=None,
        met_01=0.3299, met_02=71_944.8667, met_03=-0.0583, met_04=-0.1801, met_06=0.0082,
        met_07=0.0125, met_08=-0.1388, met_09=0.6954, all_in=-0.3686,
        scores={"MET-01": 75, "MET-02": 75, "MET-04": 25, "MET-06": 25, "MET-07": 25, "MET-08": 5},
        average=33.50, composite=34, band="At risk",
        flags={"SEVERE_OPERATING_DEFICIT", "STRUCTURAL_DEFICIT", "HIGH_DISCOUNT_RATE"}),
}

# Five years, FY2020 to FY2024
HISTORY = {
    KENYON: dict(
        fte_enrollment=(1939, 1858, 2057, 2068, 2002),
        core_revenues=(148_518_786, 120_210_260, 194_571_352, 169_367_653, 186_900_457),
        expendable_net_assets_used=(401_831_089, 412_626_344, 357_604_205, 354_123_853, 394_455_013),
        met_01_tuition_dependence=(0.4304, 0.3886, 0.3458, 0.3944, 0.3508),
        met_03_endowment_growth=(-0.0069, 0.3021, -0.0526, 0.0836, 0.1184),
        met_04_enrollment_trend=(None, None, 0.0609, 0.0665, 0.0325),
        met_06_primary_reserve_ratio=(3.4908, 3.6484, 2.7166, 2.5917, 2.6924),
        met_07_viability_ratio=(1.4956, 1.5480, 1.3526, 1.3474, 1.5154),
        met_08_core_operating_margin=(0.2249, 0.0592, 0.3234, 0.1933, 0.2161),
        met_09_tuition_discount_rate=(0.3896, 0.4603, 0.4411, 0.4612, 0.4775),
        all_in_operating_margin=(0.1026, 0.5267, 0.0794, 0.3123, 0.3982),
        composite_score=(97, 97, 98, 98, 93),
        band=("Strong",) * 5),
    CAPITAL: dict(
        fte_enrollment=(3384, 2998, 2783, 2622, 2448),
        core_revenues=(77_855_293, 78_420_720, 78_548_122, 77_010_573, 65_599_859),
        expendable_net_assets_used=(None, 165_929_829, 147_845_357, 148_725_750, 142_266_967),
        met_01_tuition_dependence=(0.6098, 0.5928, 0.5555, 0.5449, 0.6064),
        met_03_endowment_growth=(0.0108, 0.2743, -0.0841, 0.0454, 0.0728),
        met_04_enrollment_trend=(None, None, -0.1776, -0.2252, -0.2766),
        met_06_primary_reserve_ratio=(None, 2.2641, 1.8934, 1.9077, 1.7947),
        met_07_viability_ratio=(None, 6.1660, 5.9972, 3.8779, 3.7216),
        met_08_core_operating_margin=(0.0038, 0.0655, 0.0059, -0.0123, -0.2084),
        met_09_tuition_discount_rate=(0.5447, 0.5398, 0.5488, 0.5553, 0.5600),
        all_in_operating_margin=(-0.0373, 0.3254, -0.3092, 0.0412, -0.0525),
        composite_score=(63, 86, 69, 63, 54),
        band=("Adequate", "Strong", "Adequate", "Adequate", "Below average")),
    WITTENBERG: dict(
        fte_enrollment=(1638, 1547, 1310, 1330, 1343),
        core_revenues=(48_644_924, 64_161_040, 48_228_140, 51_931_056, 50_362_942),
        expendable_net_assets_used=(59_757_085, 89_413_889, 65_976_681, -350_014, 472_074),
        met_01_tuition_dependence=(0.4310, 0.2967, 0.3523, 0.2947, 0.3299),
        met_03_endowment_growth=(-0.0223, 0.0782, -0.1335, -0.0572, -0.0583),
        met_04_enrollment_trend=(None, None, -0.2002, -0.1880, -0.1801),
        met_06_primary_reserve_ratio=(1.1097, 1.7216, 1.1618, -0.0059, 0.0082),
        met_07_viability_ratio=(0.8567, 1.9947, 1.6354, -0.0089, 0.0125),
        met_08_core_operating_margin=(-0.1070, 0.1905, -0.1775, -0.1475, -0.1388),
        met_09_tuition_discount_rate=(0.6395, 0.6579, 0.6700, 0.7030, 0.6954),
        all_in_operating_margin=(-0.2252, 0.0432, -0.1116, -0.2992, -0.3686),
        composite_score=(65, 95, 56, 27, 34),
        band=("Adequate", "Strong", "Adequate", "At risk", "At risk")),
}

# FY2024 schools raising each flag, from the V6 re-run and the draw cap section
FLAG_COUNTS_2024 = {
    "NO_PLANT_DEBT": 417, "SEVERE_OPERATING_DEFICIT": 338, "SEVERE_ENROLLMENT_DECLINE": 304,
    "STRUCTURAL_DEFICIT": 248, "HIGH_DISCOUNT_RATE": 190, "FTE_IMPLAUSIBLY_LOW": 177,
    "EXPENDABLE_CAPPED": 134, "EXPENDABLE_ZERO_SUSPECT": 116, "EXTREME_TUITION_DEPENDENCY": 111,
    "VERY_HIGH_ENDOWMENT_PER_FTE": 88, "NEGATIVE_EXPENDABLE_ASSETS": 74,
    "NEGATIVE_VIABILITY_RATIO": 61, "DRAW_CAPPED": 35, "HOSPITAL_REVENUE_NOTE": 32,
    "SHORT_ENROLLMENT_TREND": 18, "SYSTEM_REPORTING": 11, "NEGATIVE_NET_TUITION": 0,
}
BANDS_2024 = {"Strong": 536, "Adequate": 567, "Below average": 299, "At risk": 130}
DRAW_CAPPED_BY_YEAR = (25, 19, 10, 37, 35)
