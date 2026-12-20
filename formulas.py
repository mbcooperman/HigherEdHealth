"""The formulas in SPEC.md, as pure functions: no files, no database.

None means null. Every ratio returns None, never zero, when an input is
missing or the denominator is zero.
"""
import scoring_config as cfg


def ratio(numerator, denominator):
    if numerator is None or not denominator:
        return None
    return round(numerator / denominator, cfg.DECIMALS)


# --- Pre-processing ---------------------------------------------------------

def fte_enrollment(undergraduate, graduate, professional_practice):
    """PRE-01. A blank part counts as zero if any part is filled in."""
    parts = [p for p in (undergraduate, graduate, professional_practice) if p is not None]
    return sum(parts) if parts else None


def net_tuition_revenue(f2d01):
    """PRE-02. F2D01 is already net of allowances."""
    return f2d01


def endowment_draw_used(draw, endowment_boy):
    """PRE-03, first half. Returns (draw counted in core revenues, was it capped)."""
    if draw is None:
        return 0.0, False
    draw = abs(draw)
    if endowment_boy is not None:
        cap = cfg.DRAW_CAP_SHARE * endowment_boy
        if draw > cap:
            return cap, True
    return draw, False


def core_revenues(total_revenues, investment_income, draw_used):
    """PRE-03, second half."""
    if total_revenues is None or investment_income is None:
        return None
    return total_revenues - investment_income + draw_used


def expendable_net_assets(reported, unrestricted, temp_restricted):
    """PRE-04. Returns (value used, flag name or None)."""
    if reported is None:
        return None, None
    if reported == 0 and unrestricted:
        return None, "EXPENDABLE_ZERO_SUSPECT"
    ceiling = (unrestricted or 0) + (temp_restricted or 0)
    if reported > ceiling:
        return ceiling, "EXPENDABLE_CAPPED"
    return reported, None


def endowment_value(reported, has_endowment_code):
    """PRE-05. No endowment means $0; any other blank stays null."""
    return 0.0 if has_endowment_code == cfg.NO_ENDOWMENT_CODE else reported


def is_system_reporting(total_expenses, system_total_expenses):
    """PRE-06. Campus expenses paired with a system-wide balance sheet."""
    if total_expenses is None or not system_total_expenses:
        return False
    gap = abs(total_expenses - system_total_expenses) / system_total_expenses
    return gap > cfg.SYSTEM_REPORTING_TOLERANCE


# --- Metrics ----------------------------------------------------------------

def tuition_dependence(net_tuition, core):
    """MET-01"""
    return ratio(net_tuition, core)


def endowment_per_fte(endowment_eoy, fte):
    """MET-02"""
    return ratio(endowment_eoy, fte)


def endowment_growth(endowment_boy, endowment_eoy):
    """MET-03 (context)"""
    if endowment_boy is None or endowment_eoy is None:
        return None
    return ratio(endowment_eoy - endowment_boy, endowment_boy)


def enrollment_trend(fte_by_year, year):
    """MET-04. Returns (change, years spanned), or (None, None)."""
    current = fte_by_year.get(year)
    if current is None:
        return None, None
    for span in cfg.TREND_SPANS:
        earlier = fte_by_year.get(year - span)
        if earlier:
            return ratio(current - earlier, earlier), span
    return None, None


def primary_reserve_ratio(expendable, total_expenses):
    """MET-06"""
    return ratio(expendable, total_expenses)


def viability_ratio(expendable, debt):
    """MET-07"""
    return ratio(expendable, debt)


def operating_margin(revenues, total_expenses):
    """MET-08 with core revenues; the all-in margin with total revenues."""
    if revenues is None or total_expenses is None:
        return None
    return ratio(revenues - total_expenses, revenues)


def tuition_discount_rate(net_tuition, discount):
    """MET-09 (context)"""
    if net_tuition is None or discount is None:
        return None
    return ratio(discount, net_tuition + discount)


def is_structural_deficit(margins):
    """True or False for a full run of years; None if any year is missing."""
    if len(margins) < cfg.STRUCTURAL_DEFICIT_YEARS or any(m is None for m in margins):
        return None
    return all(m < 0 for m in margins)


# --- Scoring ----------------------------------------------------------------

def score_tuition_dependence(value):
    if value is None:
        return None
    for limit, score in cfg.TUITION_DEPENDENCE_BANDS:
        if value < limit:
            return score
    return cfg.TUITION_DEPENDENCE_FLOOR


def score_higher_is_better(metric, value):
    if value is None:
        return None
    for limit, score in cfg.HIGHER_IS_BETTER_BANDS[metric]:
        if value >= limit:
            return score
    if metric == "MET-02":
        return cfg.ENDOWMENT_ABOVE_ZERO_SCORE if value > 0 else cfg.ENDOWMENT_ZERO_SCORE
    return cfg.HIGHER_IS_BETTER_FLOOR[metric]


def score_viability(value, expendable, debt):
    if debt == 0:
        if expendable is None:
            return None
        return cfg.NO_DEBT_SCORE if expendable >= 0 else cfg.NO_DEBT_NEGATIVE_ASSETS_SCORE
    return score_higher_is_better("MET-07", value)


def composite_score(scores):
    """Returns (weighted average, composite, metrics available).

    Whole-number arithmetic, so a true half always rounds up.
    """
    available = {m: s for m, s in scores.items() if s is not None}
    if len(available) < cfg.MIN_METRICS_FOR_SCORE:
        return None, None, len(available)
    points = sum(cfg.WEIGHTS[m] * s for m, s in available.items())
    weight = sum(cfg.WEIGHTS[m] for m in available)
    composite = (2 * points + weight) // (2 * weight)
    return round(points / weight, cfg.DECIMALS), composite, len(available)


def score_band(composite):
    if composite is None:
        return None
    return next(name for floor, name in cfg.SCORE_BANDS if composite >= floor)
