"""Data access, labels, explanations and band colors shared by every page."""
import html
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

import scoring_config as cfg

DB = Path(__file__).resolve().parent.parent / "dashboard.db"
PROVISIONAL_YEAR = 2024

# Display choices only; they don't affect any score.
RATIO_DISPLAY_CAP = 10           # ratios above this are shown as "10+"
DEFAULT_MIN_FTE = 500            # the Rankings size filter, on by default

# One color per band, used on every page. Checked for separation under three
# kinds of color blindness, and always shown with the band's name.
BAND_COLORS = {
    "Strong": "#0a7d5a",
    "Adequate": "#4a9be8",
    "Below average": "#f2a600",
    "At risk": "#c8323a",
}
BANDS = [name for _, name in cfg.SCORE_BANDS]

METRICS = [
    dict(id="MET-06", label="Primary reserve ratio", value="met_06_primary_reserve_ratio",
         score="score_primary_reserve", kind="ratio", better="Higher",
         question="How long could the school run on its spendable reserves?",
         explain="Spendable reserves divided by a year of expenses. A ratio of 0.40 means the "
                 "reserves would cover about 40% of a year."),
    dict(id="MET-08", label="Core operating margin", value="met_08_core_operating_margin",
         score="score_core_margin", kind="percent", better="Higher",
         question="Does it cover its costs without relying on market gains?",
         explain="The share of core revenues left after expenses. Core revenues leave out "
                 "investment returns but include the endowment money the school spent, up to "
                 f"{cfg.DRAW_CAP_SHARE:.0%} of its endowment at the start of the year."),
    dict(id="MET-04", label="Enrollment trend", value="met_04_enrollment_trend",
         score="score_enrollment_trend", kind="percent", better="Higher",
         question="Is enrollment growing or shrinking?",
         explain="The change in full-time equivalent (FTE) students over 4 years, or over 3 or 2 "
                 "years when there isn't enough earlier data."),
    dict(id="MET-02", label="Endowment per student", value="met_02_endowment_per_fte",
         score="score_endowment_per_fte", kind="dollars", better="Higher",
         question="How much endowment backs each student?",
         explain="The endowment at the end of the year divided by FTE students. A school with no "
                 "endowment counts as $0."),
    dict(id="MET-01", label="Tuition dependence", value="met_01_tuition_dependence",
         score="score_tuition_dependence", kind="percent", better="Lower",
         question="How much of its core revenue comes from tuition?",
         explain="Tuition after discounts, as a share of core revenues. Lower is better, because a "
                 "school that leans on tuition is hurt more when enrollment falls."),
    dict(id="MET-07", label="Viability ratio", value="met_07_viability_ratio",
         score="score_viability", kind="ratio", better="Higher",
         question="Could its spendable reserves cover its building debt?",
         explain="Spendable reserves divided by debt on buildings and equipment. A ratio of 1.0 "
                 "means the reserves would just cover it."),
]
for _m in METRICS:
    _m["weight"] = cfg.WEIGHTS[_m["id"]]
METRICS.sort(key=lambda m: -m["weight"])

# Shown beside the scored metrics, but not part of any score.
CONTEXT_METRICS = [
    dict(label="Tuition discount rate", value="met_09_tuition_discount_rate", kind="percent",
         explain="The share of listed tuition given back to students as discounts and aid."),
    dict(label="Endowment growth", value="met_03_endowment_growth", kind="percent",
         explain="The change in the endowment over the year."),
    dict(label="All-in operating margin", value="all_in_operating_margin", kind="percent",
         explain="The operating margin with investment gains and losses included."),
]
METRIC_LABELS = {m["value"]: m["label"] for m in METRICS}


# --- Data -------------------------------------------------------------------

def require_database():
    if not DB.exists():
        st.error("The dashboard database is missing. Run `python build_database.py` first.")
        st.stop()


@st.cache_data
def _read(sql, params, version):
    db = sqlite3.connect(f"{DB.as_uri()}?mode=ro", uri=True)
    try:
        return pd.read_sql_query(sql, db, params=params)
    finally:
        db.close()


def query(sql, params=()):
    """Read-only query, cached until dashboard.db is rebuilt."""
    return _read(sql, tuple(params), DB.stat().st_mtime_ns)


def school_list():
    """One row per school, under its most recent name."""
    return query("""SELECT unitid, institution_name, city, state, MAX(fiscal_year) AS last_year
                    FROM institution_year GROUP BY unitid
                    ORDER BY institution_name COLLATE NOCASE, state""")


def school_history(unitid):
    values = ", ".join(f"m.{m['value']}" for m in METRICS + CONTEXT_METRICS)
    points = ", ".join(f"s.{m['score']}" for m in METRICS)
    return query(f"""SELECT i.unitid, i.fiscal_year, i.institution_name, i.city, i.state, i.closed_date,
                            i.has_finance_data, i.has_endowment, i.plant_related_debt,
                            m.fte_enrollment, m.endowment_eoy_used, m.met_04_trend_years,
                            {values}, {points},
                            s.metrics_available, s.composite_score, s.band, s.is_partial,
                            s.status AS score_status
                     FROM institution_year i JOIN metrics m USING (unitid, fiscal_year)
                     JOIN scores s USING (unitid, fiscal_year)
                     WHERE i.unitid = ? ORDER BY i.fiscal_year""", (int(unitid),))


def school_flags(unitid, year):
    return query("SELECT flag, detail FROM flags WHERE unitid = ? AND fiscal_year = ?",
                 (int(unitid), int(year)))


def years():
    return query("SELECT DISTINCT fiscal_year FROM scores ORDER BY 1 DESC").fiscal_year.tolist()


# --- Formatting -------------------------------------------------------------

def missing(value):
    return value is None or pd.isna(value)


def show(value, kind):
    """A raw value as text."""
    if missing(value):
        return "Not available"
    if kind == "ratio" and value > RATIO_DISPLAY_CAP:
        return f"{RATIO_DISPLAY_CAP}+"
    size = abs(value)
    text = {"percent": f"{size:,.1%}", "dollars": f"${size:,.0f}",
            "count": f"{size:,.0f}", "ratio": f"{size:,.2f}"}[kind]
    # No minus sign on a value that rounds to zero.
    return f"−{text}" if value < 0 and any(d in text for d in "123456789") else text


def money(value):
    """A large dollar amount, shortened."""
    if missing(value):
        return "Not reported"
    for size, unit in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(value) >= size:
            return f"${value / size:,.1f}{unit}"
    return f"${value:,.0f}"


def plain(text):
    """Escapes $ so Streamlit doesn't read it as math."""
    return text.replace("$", r"\$")


def tint(color, alpha=0.16):
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r},{g},{b},{alpha})"


def band_badge(band, large=False):
    """The band's name on a tint of its color, with a solid dot."""
    color = BAND_COLORS[band]
    return (f'<span style="display:inline-flex;align-items:center;gap:.45em;background:{tint(color)};'
            f'border-radius:999px;padding:.2em .8em;font-size:{"1.1rem" if large else "0.9rem"};'
            f'font-weight:600;white-space:nowrap"><span style="width:.7em;height:.7em;'
            f'border-radius:50%;background:{color}"></span>{html.escape(band)}</span>')


def band_key():
    """Band names, colors and score ranges."""
    tops = [100] + [floor - 1 for floor, _ in cfg.SCORE_BANDS[:-1]]
    st.markdown(" &nbsp;&nbsp; ".join(
        f'<span style="white-space:nowrap">{band_badge(name)} {floor}–{top}</span>'
        for (floor, name), top in zip(cfg.SCORE_BANDS, tops)), unsafe_allow_html=True)


def join_words(items):
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def provisional_note(year):
    if year == PROVISIONAL_YEAR:
        st.caption(f"FY{year} finance data is a provisional IPEDS release and may be revised.")


# --- Plain-English explanations ---------------------------------------------

def unscored_reason(row):
    """Why a school has no composite score for one year."""
    start = f"**No score for FY{row.fiscal_year}.** "
    if row.score_status == "SYSTEM_REPORTING":
        return start + ("This school reports expenses for this campus alone, but its reserves and debt "
                        "cover its whole multi-campus system. Comparing the two would give a misleading "
                        "result, so it isn't scored. The endowment shown may also be system-wide.")
    if not row.has_finance_data:
        return start + ("IPEDS has no finance data for this school for that year, so its financial health "
                        "can't be scored. This can happen when a parent campus reports for it.")
    return start + (f"Only {row.metrics_available} of the {len(METRICS)} metrics could be calculated from "
                    f"what the school reported, and a score needs at least {cfg.MIN_METRICS_FOR_SCORE}.")


def partial_reason(row):
    """Why a composite score is marked partial."""
    absent = [m["label"].lower() for m in METRICS if missing(row[m["score"]])]
    text = (f"**Partial score.** It leaves out {join_words(absent)}, and the remaining metrics are "
            "reweighted to fill the gap.")
    if row.fiscal_year in cfg.PARTIAL_YEARS:
        text += (" The enrollment data starts in FY2020, so no trend can be calculated for FY2020 or "
                 "FY2021. Don't compare these scores directly with later years.")
    if missing(row.score_primary_reserve):
        text += " The school's spendable reserves are missing or look misreported."
    return text


_CAP = f"{cfg.DRAW_CAP_SHARE:.0%}"
# flag: (is it a warning sign about the school?, title, explanation)
FLAG_TEXT = {
    "STRUCTURAL_DEFICIT": (True, f"Operating deficits {cfg.STRUCTURAL_DEFICIT_YEARS} years in a row",
        "Core revenues didn't cover expenses in any of those years."),
    "SEVERE_OPERATING_DEFICIT": (True, "Large operating deficit",
        f"The shortfall was more than {-cfg.FLAG_OPERATING_DEFICIT:.0%} of core revenues."),
    "SEVERE_ENROLLMENT_DECLINE": (True, "Steep enrollment decline",
        f"Enrollment has fallen by more than {-cfg.FLAG_ENROLLMENT_DECLINE:.0%}."),
    "NEGATIVE_EXPENDABLE_ASSETS": (True, "No spendable reserves", "Spendable reserves are below zero."),
    "NEGATIVE_VIABILITY_RATIO": (True, "Building debt with no reserves behind it",
        "The school owes money on its buildings, and its spendable reserves are below zero."),
    "EXTREME_TUITION_DEPENDENCY": (True, "Almost entirely dependent on tuition",
        f"More than {cfg.FLAG_TUITION_DEPENDENCE:.0%} of core revenues come from tuition."),
    "HIGH_DISCOUNT_RATE": (True, "Heavy tuition discounting",
        f"More than {cfg.FLAG_DISCOUNT_RATE:.0%} of listed tuition goes back to students as discounts and aid."),
    "NEGATIVE_NET_TUITION": (True, "Negative tuition revenue",
        "Tuition after discounts is below zero. This may be a reporting error."),
    "FTE_IMPLAUSIBLY_LOW": (False, "Very small enrollment",
        f"There are fewer than {cfg.FLAG_FTE_LOW} full-time equivalent students, so per-student figures "
        "can swing widely."),
    "VERY_HIGH_ENDOWMENT_PER_FTE": (False, "Very large endowment per student",
        f"It is over ${cfg.FLAG_ENDOWMENT_PER_FTE:,}. This may be real or a reporting error."),
    "NO_PLANT_DEBT": (False, "No building debt",
        "There is no viability ratio to calculate. The school earns full points for that metric unless "
        "its spendable reserves are negative."),
    "HOSPITAL_REVENUE_NOTE": (False, "Hospital revenue",
        "Hospital revenue counts toward core revenues, which makes the school look less dependent on tuition."),
    "SHORT_ENROLLMENT_TREND": (False, "Short enrollment trend",
        f"The trend covers less than {cfg.FULL_TREND_SPAN} years, so it may understate a long decline."),
    "EXPENDABLE_ZERO_SUSPECT": (False, "Spendable reserves look misreported",
        "The school reported exactly $0 in spendable reserves alongside other unrestricted net assets. "
        "The zero is treated as missing."),
    "EXPENDABLE_CAPPED": (False, "Spendable reserves adjusted down",
        "The school reported more spendable reserves than its own net assets allow, so the figure is capped."),
    "DRAW_CAPPED": (False, "Endowment spending adjusted down",
        f"The school reported spending more than {_CAP} of its endowment in one year. Only {_CAP} is counted."),
}
# Explained elsewhere on the page instead of in the flag list.
STATUS_FLAGS = {"PARTIAL_SCORE", "INSUFFICIENT_DATA_FOR_SCORE", "SYSTEM_REPORTING"}


def flag_detail(detail):
    for old, new in (("$-", "−$"), ("Expendable net assets", "Spendable reserves"),
                     ("FTE change", "Enrollment change"), ("per FTE", "per student"),
                     ("plant-related debt", "building debt"), ("Reported draw", "Reported spending"),
                     (" -", " −")):
        detail = detail.replace(old, new)
    return detail
