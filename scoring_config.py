"""Every threshold, weight and limit used by the pipeline.

These values come from SPEC.md. Change SPEC.md and its change log first, then
change them here. No other file may contain a threshold or weight.
"""

# --- Scope -----------------------------------------------------------------
SCOPE = {"CONTROL": "2", "ICLEVEL": "1", "DEGGRANT": "1", "CYACTIVE": "1"}
NO_ENDOWMENT_CODE = "2"          # F2FHA: the school says it has no endowment
EF_TOTAL_ROW_CODE = "1"          # EFALEVEL: all students total

# --- Pre-processing --------------------------------------------------------
DRAW_CAP_SHARE = 0.20            # PRE-03: most of F2H01 that counts as a draw
SYSTEM_REPORTING_TOLERANCE = 0.01  # PRE-06: |F2E131 - F2I07| / F2I07

# --- Metrics ---------------------------------------------------------------
TREND_SPANS = (4, 3, 2)          # MET-04: years back, longest first
FULL_TREND_SPAN = 4
STRUCTURAL_DEFICIT_YEARS = 3     # straight years of negative core margin
DECIMALS = 4

# --- Flags -----------------------------------------------------------------
FLAG_FTE_LOW = 100
FLAG_NET_TUITION_NEGATIVE = 0
FLAG_TUITION_DEPENDENCE = 0.90
FLAG_HOSPITAL_REVENUE = 0
FLAG_ENDOWMENT_PER_FTE = 500_000
FLAG_ENROLLMENT_DECLINE = -0.20
FLAG_EXPENDABLE_NEGATIVE = 0
FLAG_VIABILITY_NEGATIVE = 0
FLAG_OPERATING_DEFICIT = -0.10
FLAG_DISCOUNT_RATE = 0.60

# --- Scoring ---------------------------------------------------------------
WEIGHTS = {
    "MET-01": 10,   # tuition dependence
    "MET-02": 15,   # endowment per FTE
    "MET-04": 20,   # enrollment trend
    "MET-06": 25,   # primary reserve ratio
    "MET-07": 10,   # viability ratio
    "MET-08": 20,   # core operating margin
}

# Lower is better: the first limit the value is UNDER wins.
TUITION_DEPENDENCE_BANDS = ((0.30, 100), (0.50, 75), (0.65, 60), (0.80, 40), (0.90, 20))
TUITION_DEPENDENCE_FLOOR = 5

# Higher is better: the first limit the value is AT OR ABOVE wins.
HIGHER_IS_BETTER_BANDS = {
    "MET-02": ((100_000, 100), (50_000, 75), (20_000, 50), (5_000, 25)),
    "MET-04": ((0.05, 100), (-0.02, 75), (-0.10, 50), (-0.20, 25)),
    "MET-06": ((0.40, 100), (0.20, 75), (0.10, 50), (0.0, 25)),
    "MET-07": ((1.25, 100), (0.75, 75), (0.40, 50), (0.0, 25)),
    "MET-08": ((0.05, 100), (0.0, 75), (-0.03, 50), (-0.08, 25)),
}
HIGHER_IS_BETTER_FLOOR = {"MET-04": 5, "MET-06": 0, "MET-07": 0, "MET-08": 5}
ENDOWMENT_ABOVE_ZERO_SCORE = 10  # MET-02 between $0 and the lowest band
ENDOWMENT_ZERO_SCORE = 0

NO_DEBT_SCORE = 100              # MET-07, expendable net assets 0 or more
NO_DEBT_NEGATIVE_ASSETS_SCORE = 0

MIN_METRICS_FOR_SCORE = 3
PARTIAL_YEARS = (2020, 2021)     # no enrollment trend: FTE data starts in FY2020

SCORE_BANDS = ((75, "Strong"), (55, "Adequate"), (35, "Below average"), (0, "At risk"))
