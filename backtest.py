"""Back-test against closed colleges: SPEC.md, "Back-test against closed colleges".

    python backtest.py

Reads highered_health.db (read-only) and the existing scores. It changes no
formula, threshold or weight. BACKTEST.md holds the write-up.

Rules
  closed      coded D or M in any year's HD file, while in scope in that file
  merged      coded C in its latest closure code, while in scope
  stayed open active in the FY2024 HD file and never coded D, M or C
  score used  the latest fiscal year with finance data that ended at least one
              year before the closure date, using the fiscal year end in the
              IPEDS flags file
  merge date  IPEDS gives none, so July 1 of the first file coded C is used,
              unless an earlier file gave a closure date
"""
import calendar
import sqlite3
from collections import Counter
from datetime import date
from math import comb, sqrt

import scoring_config as cfg
from build_database import DEFAULT_DB, YEARS

BANDS = [name for _, name in cfg.SCORE_BANDS]
LOW = ("Below average", "At risk")
IN_SCOPE = ("2", "1", "1")       # CONTROL, ICLEVEL, DEGGRANT


def closure_date(text):
    """'05/10/2024' -> date, or None."""
    text = (text or "").strip()
    if text in ("", "-2", "00/00/0000"):
        return None
    month, day, year = map(int, text.split("/"))
    return date(year, month, day)


def year_end(text):
    """FYEND '062023' -> the last day of that month, or None."""
    text = (text or "").strip()
    if len(text) != 6 or not text.isdigit():
        return None
    month, year = int(text[:2]), int(text[2:])
    return date(year, month, calendar.monthrange(year, month)[1])


def a_year_before(day):
    return day.replace(year=day.year - 1, day=28 if (day.month, day.day) == (2, 29) else day.day)


def year_to_score(ends, closed):
    """The latest fiscal year in {year: end date} ending a year or more before closed."""
    eligible = [year for year, end in ends.items() if end <= a_year_before(closed)]
    return max(eligible, default=None)


def wilson(hits, total, z=1.96):
    """95% interval for a share."""
    share, spread = hits / total, z * z / total
    middle = (share + spread / 2) / (1 + spread)
    margin = z * sqrt(share * (1 - share) / total + spread / (4 * total)) / (1 + spread)
    return middle - margin, middle + margin


CHAIN = {"Independence University", "Stevens-Henager College", "California College San Diego",
         "California College San Diego-CollegeAmerica-Phoenix"}   # one owner, all closed 2021-08-01


def load(db_path=DEFAULT_DB):
    db = sqlite3.connect(f"{db_path.as_uri()}?mode=ro", uri=True)
    directory, ends = {}, {}
    for year in YEARS:
        for row in db.execute(f"""SELECT UNITID, INSTNM, STABBR, CONTROL, ICLEVEL, DEGGRANT, CYACTIVE, ACT, CLOSEDAT
                                  FROM raw_hd_{year}"""):
            directory.setdefault(int(row[0]), {})[year] = tuple(v.strip() for v in row[1:])
        for unitid, text in db.execute(f"SELECT UNITID, FYEND FROM raw_flags_{year}"):
            ends[int(unitid), year] = year_end(text)
    scores = {(r[0], r[1]): dict(zip(("finance", "fte", "score", "band", "partial", "status"), r[2:]))
              for r in db.execute("""SELECT unitid, fiscal_year, has_finance_data, fte_enrollment, composite_score,
                                            band, is_partial, scores.status
                                     FROM scores JOIN metrics USING (unitid, fiscal_year)
                                     JOIN institution_year USING (unitid, fiscal_year)""")}
    db.close()
    return directory, ends, scores


def run(db_path=DEFAULT_DB):
    directory, ends, scores = load(db_path)
    gone, excluded, coded = [], [], set()
    for unitid, files in directory.items():
        codes = {year: f[6] for year, f in files.items() if f[6] in ("D", "M", "C")}
        if not codes:
            continue
        coded.add(unitid)
        in_scope = [year for year in codes if files[year][2:5] == IN_SCOPE]
        was_scored = any((unitid, year) in scores for year in YEARS)
        latest = max(codes)
        dates = [closure_date(files[year][7]) for year in sorted(files)]
        dates = [d for d in dates if d]
        merged = codes[latest] == "C"
        school = dict(unitid=unitid, name=files[latest][0], state=files[latest][1], code=codes[latest],
                      merged=merged, dated=bool(dates),
                      closed=dates[-1] if dates else date(min(codes), 7, 1) if merged else None)
        if not in_scope:
            if was_scored:
                excluded.append(school | dict(reason="Not a private nonprofit 4-year school when it closed"))
            continue
        school["name"], school["state"] = files[max(in_scope)][:2]
        available = {year: ends[unitid, year] for year in YEARS
                     if (unitid, year) in scores and scores[unitid, year]["finance"] and ends.get((unitid, year))}
        year = year_to_score(available, school["closed"]) if school["closed"] else None
        school["year"] = year
        if year is None:
            reason = ("No finance data in any year on hand" if not available
                      else "No finance data from a fiscal year that ended a year or more before")
            excluded.append(school | dict(reason=reason))
        elif scores[unitid, year]["score"] is None:
            excluded.append(school | dict(reason=f"FY{year} could not be scored ({scores[unitid, year]['status']})"))
        else:
            gone.append(school | scores[unitid, year] | dict(
                year_end=available[year], months=(school["closed"] - available[year]).days / 30.44))
    last = max(YEARS)
    still_open = {u for u, files in directory.items() if last in files and files[last][5] == "1" and u not in coded}
    open_scores = [dict(unitid=u, year=y) | s for (u, y), s in scores.items()
                   if u in still_open and s["score"] is not None]
    ever = {u for u, _ in scores}
    return dict(closed=sorted((g for g in gone if not g["merged"]), key=lambda g: (g["closed"], g["name"])),
                merged=sorted((g for g in gone if g["merged"]), key=lambda g: (g["closed"], g["name"])),
                excluded=sorted(excluded, key=lambda g: (g["merged"], g["closed"] or date.min, g["name"])),
                open=open_scores, unexplained=len(ever - coded - {u for u, f in directory.items() if last in f}))


def share_low(rows):
    return sum(r["band"] in LOW for r in rows) / len(rows)


def matched_shares(closed, open_rows):
    """Band shares of open schools, weighted to the closed schools' mix of years."""
    weights = Counter(r["year"] for r in closed)
    shares = Counter()
    for year, count in weights.items():
        rows = [r for r in open_rows if r["year"] == year]
        for band in BANDS:
            shares[band] += count / len(closed) * sum(r["band"] == band for r in rows) / len(rows)
    return shares


def chance_of_result(closed, open_rows):
    """Chance of at least this many low-band schools if closing had nothing to do with band.

    Exact, and compares only within each fiscal year.
    """
    outcome = {0: 1.0}
    for year, n in Counter(r["year"] for r in closed).items():
        rows = [r for r in closed + open_rows if r["year"] == year]
        low, total = sum(r["band"] in LOW for r in rows), len(rows)
        year_outcome = {k: comb(low, k) * comb(total - low, n - k) / comb(total, n)
                        for k in range(max(0, n - total + low), min(n, low) + 1)}
        combined = Counter()
        for a, p in outcome.items():
            for b, q in year_outcome.items():
                combined[a + b] += p * q
        outcome = combined
    hits = sum(r["band"] in LOW for r in closed)
    return sum(p for k, p in outcome.items() if k >= hits)


def closed_after_rating(result, scores, year=2022):
    """{low-rated?: (closed later, all)} for every school scored in one year.

    Counts schools that closed after June 30 of that year or are still open.
    """
    later = {r["unitid"] for r in result["closed"] + result["excluded"]
             if not r["merged"] and r["closed"] and r["closed"] > date(year, 6, 30)}
    still_open = {r["unitid"] for r in result["open"]}
    found = {True: [0, 0], False: [0, 0]}
    for (unitid, y), s in scores.items():
        if y == year and s["score"] is not None and unitid in later | still_open:
            found[s["band"] in LOW][0] += unitid in later
            found[s["band"] in LOW][1] += 1
    return {low: tuple(counts) for low, counts in found.items()}


def table(headings, rows, right=()):
    lines = ["| " + " | ".join(headings) + " |",
             "| " + " | ".join("---:" if i in right else "---" for i in range(len(headings))) + " |"]
    return "\n".join(lines + ["| " + " | ".join(map(str, row)) + " |" for row in rows])


def report(result):
    closed, open_rows = result["closed"], result["open"]
    years = sorted({r["year"] for r in closed})
    same_years = [r for r in open_rows if r["year"] in years]
    matched = matched_shares(closed, open_rows)
    hits = sum(r["band"] in LOW for r in closed)
    low, high = wilson(hits, len(closed))
    print(f"Closed: {hits} of {len(closed)} low ({hits / len(closed):.1%}, 95% interval {low:.1%} to {high:.1%}); "
          f"open, matched years: {matched[LOW[0]] + matched[LOW[1]]:.1%}; chance {chance_of_result(closed, open_rows):.2g}")
    print(f"Partial: {sum(r['partial'] for r in closed)} of {len(closed)}; unexplained exits: {result['unexplained']}\n")
    print(table(["Band", "Closed", "Share", "Open, matched to the same years"],
                [(b, n := sum(r["band"] == b for r in closed), f"{n / len(closed):.1%}", f"{matched[b]:.1%}")
                 for b in BANDS], {1, 2, 3}), "\n")
    print(table(["Year", "Closed", "Closed low", "Open", "Open low"],
                [(f"FY{y}", len(c := [r for r in closed if r["year"] == y]), f"{share_low(c):.1%}",
                  len(o := [r for r in open_rows if r["year"] == y]), f"{share_low(o):.1%}") for y in years],
                {1, 2, 3, 4}), "\n")
    for label, test in (("500+ FTE", lambda r: (r["fte"] or 0) >= 500), ("Under 500 FTE", lambda r: (r["fte"] or 0) < 500)):
        c, o = [r for r in closed if test(r)], [r for r in same_years if test(r)]
        m = matched_shares(c, o)
        print(f"{label}: closed {sum(r['band'] in LOW for r in c)} of {len(c)} ({share_low(c):.1%}), "
              f"open {m[LOW[0]] + m[LOW[1]]:.1%}")
    for label, rows, pool in (
            ("Without the seven-college chain", [r for r in closed if r["name"] not in CHAIN], open_rows),
            ("Full scores only", [r for r in closed if not r["partial"]], [r for r in open_rows if not r["partial"]])):
        m = matched_shares(rows, pool)
        print(f"{label}: closed {sum(r['band'] in LOW for r in rows)} of {len(rows)} ({share_low(rows):.1%}), "
              f"open {m[LOW[0]] + m[LOW[1]]:.1%}")
    rates = closed_after_rating(result, load()[2])
    print("FY2022 schools that later closed: " + "; ".join(
        f"{label} {rates[low][0]} of {rates[low][1]} ({rates[low][0] / rates[low][1]:.1%})"
        for low, label in ((True, "low bands"), (False, "other bands"))))
    for key in ("closed", "merged"):
        print(f"\n{key.title()}\n" + table(
            ["School", "State", "Code", "Date", "Year scored", "Months before", "FTE", "Score", "Band", "Partial"],
            [(r["name"], r["state"], r["code"], r["closed"].isoformat() if r["dated"] else "not given",
              f"FY{r['year']}", f"{r['months']:.0f}", f"{r['fte'] or 0:,.0f}", r["score"], r["band"],
              "Yes" if r["partial"] else "No") for r in result[key]], {5, 6, 7}))
    print("\nNot scored\n" + table(["School", "State", "Code", "Date", "Reason"],
          [(r["name"], r["state"], r["code"], r["closed"].isoformat() if r["dated"] else "not given", r["reason"])
           for r in result["excluded"]]))


if __name__ == "__main__":
    report(run())
