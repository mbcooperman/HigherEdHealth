"""Builds highered_health.db from the IPEDS CSVs: SPEC.md Build plan, steps 1-4.

    python build_database.py                    full build, then dashboard.db
    python build_database.py --dashboard-only   dashboard.db from an existing build

The data folder is only ever opened for reading. The database is written to a
temporary file and swapped in at the end, so a failed build leaves the old
database in place.

Layers
  raw_*             each CSV, unchanged, all values as text
  institution_year  one row per in-scope school per fiscal year
  metrics, flags    pre-processing values, metrics, and one row per flag raised
  scores            six metric scores, composite score, band, status

dashboard.db is a small copy with every layer except the raw tables.
"""
import argparse
import csv
import hashlib
import io
import os
import re
import sqlite3
import time
from pathlib import Path

import formulas as f
import scoring_config as cfg

PROJECT = Path(__file__).resolve().parent
DEFAULT_DATA = Path(r"C:\Users\Matthew\Dropbox\HigherEd Health\Raw Data")
DEFAULT_DB = PROJECT / "highered_health.db"
DASHBOARD_DB = PROJECT / "dashboard.db"
DASHBOARD_TABLES = ("institution_year", "metrics", "scores", "flags")
YEARS = (2020, 2021, 2022, 2023, 2024)
CARNEGIE_YEAR = 2024             # the only year with CARNEGIEIC


# --- Step 1: raw layer ------------------------------------------------------

def raw_table_name(filename):
    """f2324_f2.csv -> raw_f2_2024, ef2020a_rv.csv -> raw_ef_a_2020, and so on.

    Two-year names (f2324, sfa2324) use the ending year, which is the fiscal year.
    """
    stem = re.sub(r"_rv$", "", Path(filename).stem.lower())
    if m := re.fullmatch(r"f(\d\d)(\d\d)_(f\w+)", stem):
        return f"raw_{m[3]}_20{m[2]}"
    if m := re.fullmatch(r"sfa(\d\d)(\d\d)", stem):
        return f"raw_sfa_20{m[2]}"
    if m := re.fullmatch(r"ef(\d{4})([a-z])", stem):
        return f"raw_ef_{m[2]}_{m[1]}"
    if m := re.fullmatch(r"flags(\d{4})_.+", stem):
        return f"raw_flags_{m[1]}"
    if m := re.fullmatch(r"([a-z]+\d?)_?(\d{4})(?:_(\w+))?", stem):
        return "_".join(p for p in ("raw", m[1], m[3], m[2]) if p)
    raise ValueError(f"No table name rule for {filename}")


def read_csv(path):
    """Returns (header, rows, sha256). Values are exactly as they are in the file."""
    data = path.read_bytes()
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("cp1252")
    reader = csv.reader(io.StringIO(text, newline=""))
    header = [h.strip() for h in next(reader)]
    rows = list(reader)
    for line, row in enumerate(rows, 2):
        if len(row) != len(header):
            raise ValueError(f"{path.name} row {line}: {len(row)} values, expected {len(header)}")
    return header, rows, hashlib.sha256(data).hexdigest()


def unique_names(header):
    """SQL needs unique column names, but some IPEDS headers repeat one.

    The second XEFGNDRU becomes XEFGNDRU_2, and so on. Values are not affected.
    """
    counts, names = {}, []
    for name in header:
        counts[name] = counts.get(name, 0) + 1
        names.append(name if counts[name] == 1 else f"{name}_{counts[name]}")
    return names


def build_raw(db, data_dir):
    db.execute("""CREATE TABLE raw_files (file TEXT PRIMARY KEY, table_name TEXT, rows INTEGER,
                  columns INTEGER, sha256 TEXT, loaded INTEGER)""")
    seen = {}
    for path in sorted(data_dir.rglob("*.csv")):
        table = raw_table_name(path.name)
        header, rows, digest = read_csv(path)
        duplicate = table in seen
        if duplicate and seen[table] != digest:
            raise ValueError(f"{path.name} maps to {table}, which holds a different file")
        if not duplicate:
            columns = ", ".join(f'"{h}" TEXT' for h in unique_names(header))
            db.execute(f'CREATE TABLE "{table}" ({columns})')
            db.executemany(f'INSERT INTO "{table}" VALUES ({",".join("?" * len(header))})', rows)
            seen[table] = digest
        db.execute("INSERT INTO raw_files VALUES (?,?,?,?,?,?)",
                   (str(path.relative_to(data_dir)), table, len(rows), len(header), digest,
                    0 if duplicate else 1))
    for table in seen:
        db.execute(f'CREATE INDEX "ix_{table}" ON "{table}" (UNITID)')


# --- Step 2: canonical layer ------------------------------------------------

def number(text):
    text = (text or "").strip()
    return float(text) if text else None


CANONICAL_NUMBERS = {
    "total_revenues": "F2D16", "investment_income": "F2D10", "endowment_draw": "F2H03C",
    "total_expenses": "F2E131", "system_total_expenses": "F2I07",
    "net_tuition_revenue": "F2D01", "tuition_discount_amount": "F2C08",
    "expendable_net_assets": "F2I05", "unrestricted_net_assets": "F2A04",
    "temp_restricted_net_assets": "F2A05B", "plant_related_debt": "F2I06",
    "endowment_boy": "F2H01", "endowment_eoy": "F2H02", "hospital_revenues": "F2D13",
}
CANONICAL_COLUMNS = (
    ["unitid INTEGER", "fiscal_year INTEGER", "institution_name TEXT", "city TEXT", "state TEXT",
     "control INTEGER", "level INTEGER", "degree_granting INTEGER", "active_flag INTEGER",
     "status TEXT", "closed_date TEXT", "carnegie_institutional_classification INTEGER",
     "has_finance_data INTEGER", "has_endowment TEXT"]
    + [f"{c} REAL" for c in CANONICAL_NUMBERS]
    + ["fte_undergraduate REAL", "fte_graduate REAL", "fte_professional_practice REAL",
       "fall_total_headcount REAL"])


def rows_by_id(db, table, columns, where=""):
    names = ", ".join(f'"{c}"' for c in columns)
    return {int(r[0]): dict(zip(columns, r[1:]))
            for r in db.execute(f'SELECT UNITID, {names} FROM "{table}" {where}')}


def build_canonical(db):
    db.execute(f"CREATE TABLE institution_year ({', '.join(CANONICAL_COLUMNS)}, "
               "PRIMARY KEY (unitid, fiscal_year))")
    carnegie = rows_by_id(db, f"raw_hd_{CARNEGIE_YEAR}", ["CARNEGIEIC"])
    where = "WHERE " + " AND ".join(f"TRIM({k}) = '{v}'" for k, v in cfg.SCOPE.items())
    for year in YEARS:
        schools = rows_by_id(db, f"raw_hd_{year}", ["INSTNM", "CITY", "STABBR", "CONTROL", "ICLEVEL",
                             "DEGGRANT", "CYACTIVE", "ACT", "CLOSEDAT"], where)
        finance = rows_by_id(db, f"raw_f2_{year}",
                             [*CANONICAL_NUMBERS.values(), "F2A03A", "F2FHA"])
        activity = rows_by_id(db, f"raw_efia_{year}", ["FTEUG", "FTEGD", "FTEDPP"])
        fall = rows_by_id(db, f"raw_ef_a_{year}", ["EFTOTLT"],
                          f"WHERE TRIM(EFALEVEL) = '{cfg.EF_TOTAL_ROW_CODE}'")
        out = []
        for unitid, hd in schools.items():
            fin = finance.get(unitid, {})
            money = {name: number(fin.get(field)) for name, field in CANONICAL_NUMBERS.items()}
            if money["plant_related_debt"] is None:
                money["plant_related_debt"] = number(fin.get("F2A03A"))
            if money["endowment_draw"] is not None:
                money["endowment_draw"] = abs(money["endowment_draw"])
            closed = hd["CLOSEDAT"].strip()
            ic = carnegie.get(unitid, {}).get("CARNEGIEIC")
            fte = activity.get(unitid, {})
            out.append((unitid, year, hd["INSTNM"].strip(), hd["CITY"].strip(), hd["STABBR"].strip(),
                        int(hd["CONTROL"]), int(hd["ICLEVEL"]), int(hd["DEGGRANT"]), int(hd["CYACTIVE"]),
                        hd["ACT"].strip(), None if closed in ("", "-2") else closed,
                        int(ic) if ic else None, int(bool(fin)), fin.get("F2FHA", "").strip() or None,
                        *money.values(), number(fte.get("FTEUG")), number(fte.get("FTEGD")),
                        number(fte.get("FTEDPP")), number(fall.get(unitid, {}).get("EFTOTLT"))))
        db.executemany(f"INSERT INTO institution_year VALUES ({','.join('?' * len(CANONICAL_COLUMNS))})", out)


# --- Step 3: metrics layer --------------------------------------------------

METRIC_COLUMNS = ["unitid INTEGER", "fiscal_year INTEGER", "fte_enrollment REAL",
                  "net_tuition_revenue REAL", "endowment_draw_used REAL", "core_revenues REAL",
                  "expendable_net_assets_used REAL", "endowment_boy_used REAL",
                  "endowment_eoy_used REAL", "system_reporting INTEGER",
                  "met_01_tuition_dependence REAL", "met_02_endowment_per_fte REAL",
                  "met_03_endowment_growth REAL", "met_04_enrollment_trend REAL",
                  "met_04_trend_years INTEGER", "met_06_primary_reserve_ratio REAL",
                  "met_07_viability_ratio REAL", "met_08_core_operating_margin REAL",
                  "met_09_tuition_discount_rate REAL", "all_in_operating_margin REAL"]


def calculate(school, fte_by_year):
    """Metrics and flags for one institution_year row (a dict)."""
    year, flags = school["fiscal_year"], []

    def flag(name, detail):
        flags.append((name, detail))

    fte = f.fte_enrollment(school["fte_undergraduate"], school["fte_graduate"],
                           school["fte_professional_practice"])
    net_tuition = f.net_tuition_revenue(school["net_tuition_revenue"])
    boy = f.endowment_value(school["endowment_boy"], school["has_endowment"])
    eoy = f.endowment_value(school["endowment_eoy"], school["has_endowment"])
    draw, capped = f.endowment_draw_used(school["endowment_draw"], boy)
    core = f.core_revenues(school["total_revenues"], school["investment_income"], draw)
    reported = school["expendable_net_assets"]
    expendable, problem = f.expendable_net_assets(
        reported, school["unrestricted_net_assets"], school["temp_restricted_net_assets"])
    expenses, debt = school["total_expenses"], school["plant_related_debt"]
    system = f.is_system_reporting(expenses, school["system_total_expenses"])
    trend, span = f.enrollment_trend(fte_by_year, year)

    m = {
        "unitid": school["unitid"], "fiscal_year": year, "fte_enrollment": fte,
        "net_tuition_revenue": net_tuition, "endowment_draw_used": draw if core is not None else None,
        "core_revenues": core, "expendable_net_assets_used": expendable,
        "endowment_boy_used": boy, "endowment_eoy_used": eoy, "system_reporting": int(system),
        "met_01_tuition_dependence": f.tuition_dependence(net_tuition, core),
        "met_02_endowment_per_fte": f.endowment_per_fte(eoy, fte),
        "met_03_endowment_growth": f.endowment_growth(boy, eoy),
        "met_04_enrollment_trend": trend, "met_04_trend_years": span,
        "met_06_primary_reserve_ratio": f.primary_reserve_ratio(expendable, expenses),
        "met_07_viability_ratio": f.viability_ratio(expendable, debt),
        "met_08_core_operating_margin": f.operating_margin(core, expenses),
        "met_09_tuition_discount_rate": f.tuition_discount_rate(net_tuition, school["tuition_discount_amount"]),
        "all_in_operating_margin": f.operating_margin(school["total_revenues"], expenses),
    }

    # A system-reporting school is not scored, and flags based on its mismatched
    # figures would be misleading, so this is its only flag.
    if system:
        flag("SYSTEM_REPORTING", f"Campus expenses ${expenses:,.0f}; system expenses "
                                 f"${school['system_total_expenses']:,.0f}")
        return m, flags

    def above(value, limit):
        return value is not None and value > limit

    def below(value, limit):
        return value is not None and value < limit

    if capped:
        flag("DRAW_CAPPED", f"Reported draw ${school['endowment_draw']:,.0f}; counted ${draw:,.0f}")
    if problem == "EXPENDABLE_ZERO_SUSPECT":
        flag(problem, f"Reported $0 with unrestricted net assets of ${school['unrestricted_net_assets']:,.0f}")
    elif problem == "EXPENDABLE_CAPPED":
        flag(problem, f"Reported ${reported:,.0f}; capped at ${expendable:,.0f}")
    if below(fte, cfg.FLAG_FTE_LOW):
        flag("FTE_IMPLAUSIBLY_LOW", f"FTE {fte:,.0f}")
    if below(net_tuition, cfg.FLAG_NET_TUITION_NEGATIVE):
        flag("NEGATIVE_NET_TUITION", f"Net tuition ${net_tuition:,.0f}")
    if above(m["met_01_tuition_dependence"], cfg.FLAG_TUITION_DEPENDENCE):
        flag("EXTREME_TUITION_DEPENDENCY", f"Tuition dependence {m['met_01_tuition_dependence']:.1%}")
    if above(school["hospital_revenues"], cfg.FLAG_HOSPITAL_REVENUE):
        flag("HOSPITAL_REVENUE_NOTE", f"Hospital revenue ${school['hospital_revenues']:,.0f}")
    if above(m["met_02_endowment_per_fte"], cfg.FLAG_ENDOWMENT_PER_FTE):
        flag("VERY_HIGH_ENDOWMENT_PER_FTE", f"${m['met_02_endowment_per_fte']:,.0f} per FTE")
    if below(trend, cfg.FLAG_ENROLLMENT_DECLINE):
        flag("SEVERE_ENROLLMENT_DECLINE", f"FTE change {trend:.1%} over {span} years")
    if span is not None and span < cfg.FULL_TREND_SPAN:
        flag("SHORT_ENROLLMENT_TREND", f"{span}-year change")
    if below(m["met_06_primary_reserve_ratio"], cfg.FLAG_EXPENDABLE_NEGATIVE):
        flag("NEGATIVE_EXPENDABLE_ASSETS", f"Expendable net assets ${expendable:,.0f}")
    if debt == 0:
        flag("NO_PLANT_DEBT", "Reported plant-related debt of $0")
    if below(m["met_07_viability_ratio"], cfg.FLAG_VIABILITY_NEGATIVE):
        flag("NEGATIVE_VIABILITY_RATIO", f"Viability ratio {m['met_07_viability_ratio']:.4f}")
    if below(m["met_08_core_operating_margin"], cfg.FLAG_OPERATING_DEFICIT):
        flag("SEVERE_OPERATING_DEFICIT", f"Core operating margin {m['met_08_core_operating_margin']:.1%}")
    if above(m["met_09_tuition_discount_rate"], cfg.FLAG_DISCOUNT_RATE):
        flag("HIGH_DISCOUNT_RATE", f"Discount rate {m['met_09_tuition_discount_rate']:.1%}")
    return m, flags


def build_metrics(db):
    db.execute(f"CREATE TABLE metrics ({', '.join(METRIC_COLUMNS)}, PRIMARY KEY (unitid, fiscal_year))")
    db.execute("""CREATE TABLE flags (unitid INTEGER, fiscal_year INTEGER, flag TEXT, detail TEXT,
                  PRIMARY KEY (unitid, fiscal_year, flag))""")
    # The trend uses a school's full FTE history, including years it was out of scope.
    history = {}
    for year in YEARS:
        for unitid, r in rows_by_id(db, f"raw_efia_{year}", ["FTEUG", "FTEGD", "FTEDPP"]).items():
            history.setdefault(unitid, {})[year] = f.fte_enrollment(*(number(v) for v in r.values()))

    cursor = db.execute("SELECT * FROM institution_year")
    names = [c[0] for c in cursor.description]
    results, raised = {}, []
    for row in cursor.fetchall():
        school = dict(zip(names, row))
        m, flags = calculate(school, history.get(school["unitid"], {}))
        results[m["unitid"], m["fiscal_year"]] = m
        raised += [(m["unitid"], m["fiscal_year"], *x) for x in flags]

    for (unitid, year), m in results.items():
        run = [results.get((unitid, year - back)) for back in range(cfg.STRUCTURAL_DEFICIT_YEARS)]
        margins = [None if r is None or r["system_reporting"] else r["met_08_core_operating_margin"]
                   for r in run]
        if f.is_structural_deficit(margins):
            raised.append((unitid, year, "STRUCTURAL_DEFICIT", "Core operating margin below zero: "
                           + ", ".join(f"FY{year - i} {v:.1%}" for i, v in enumerate(margins))))
    db.executemany(f"INSERT INTO metrics VALUES ({','.join('?' * len(METRIC_COLUMNS))})",
                   [tuple(m.values()) for m in results.values()])
    db.executemany("INSERT INTO flags VALUES (?,?,?,?)", raised)


# --- Step 4: scores layer ---------------------------------------------------

def build_scores(db):
    db.execute("""CREATE TABLE scores (unitid INTEGER, fiscal_year INTEGER,
        score_tuition_dependence INTEGER, score_endowment_per_fte INTEGER,
        score_enrollment_trend INTEGER, score_primary_reserve INTEGER,
        score_viability INTEGER, score_core_margin INTEGER,
        metrics_available INTEGER, weighted_average REAL, composite_score INTEGER, band TEXT,
        is_partial INTEGER, status TEXT, status_reason TEXT, PRIMARY KEY (unitid, fiscal_year))""")
    out, raised = [], []
    for (unitid, year, system, m1, m2, m4, m6, m7, m8, expendable, debt, finance) in db.execute(
            """SELECT m.unitid, m.fiscal_year, system_reporting, met_01_tuition_dependence,
               met_02_endowment_per_fte, met_04_enrollment_trend, met_06_primary_reserve_ratio,
               met_07_viability_ratio, met_08_core_operating_margin, expendable_net_assets_used,
               plant_related_debt, has_finance_data
               FROM metrics m JOIN institution_year USING (unitid, fiscal_year)""").fetchall():
        if system:
            out.append((unitid, year, *[None] * 10, 0, "SYSTEM_REPORTING",
                        "Campus expenses are paired with a system-wide balance sheet"))
            continue
        scores = {
            "MET-01": f.score_tuition_dependence(m1),
            "MET-02": f.score_higher_is_better("MET-02", m2),
            "MET-04": f.score_higher_is_better("MET-04", m4),
            "MET-06": f.score_higher_is_better("MET-06", m6),
            "MET-07": f.score_viability(m7, expendable, debt),
            "MET-08": f.score_higher_is_better("MET-08", m8),
        }
        average, composite, available = f.composite_score(scores)
        missing = ", ".join(k for k, v in scores.items() if v is None)
        partial = 0
        if composite is None:
            status = "INSUFFICIENT_DATA_FOR_SCORE"
            reason = "No finance data for this year" if not finance else f"Missing {missing}"
            raised.append((unitid, year, status, reason))
        elif year in cfg.PARTIAL_YEARS or available < len(cfg.WEIGHTS):
            status, partial = "PARTIAL_SCORE", 1
            reason = f"Missing {missing}"
            if year in cfg.PARTIAL_YEARS:
                reason += "; no enrollment trend exists before FY2022"
            raised.append((unitid, year, status, reason))
        else:
            status, reason = "COMPLETE", None
        out.append((unitid, year, *scores.values(), available, average, composite,
                    f.score_band(composite), partial, status, reason))
    db.executemany(f"INSERT INTO scores VALUES ({','.join('?' * 15)})", out)
    db.executemany("INSERT INTO flags VALUES (?,?,?,?)", raised)


# --- Run --------------------------------------------------------------------

def build(data_dir=DEFAULT_DATA, db_path=DEFAULT_DB):
    data_dir, db_path = Path(data_dir), Path(db_path)
    if not data_dir.is_dir():
        raise SystemExit(f"Data folder not found: {data_dir}")
    temporary = db_path.with_suffix(".building")
    temporary.unlink(missing_ok=True)
    db = sqlite3.connect(temporary)
    try:
        for name, step in (("Raw layer", lambda: build_raw(db, data_dir)),
                           ("Canonical layer", lambda: build_canonical(db)),
                           ("Metrics layer", lambda: build_metrics(db)),
                           ("Scores layer", lambda: build_scores(db))):
            start = time.time()
            step()
            db.commit()
            print(f"{name}: {time.time() - start:.1f}s")
    except BaseException:
        db.close()
        temporary.unlink(missing_ok=True)
        raise
    db.close()
    os.replace(temporary, db_path)
    print(f"Built {db_path} ({db_path.stat().st_size / 1e6:,.0f} MB)")


def build_dashboard(db_path=DEFAULT_DB, out_path=DASHBOARD_DB):
    """Copies the canonical, metrics, scores and flags tables, with their keys."""
    db_path, out_path = Path(db_path).resolve(), Path(out_path)
    if not db_path.exists():
        raise SystemExit(f"Database not found: {db_path}. Run the full build first.")
    temporary = out_path.with_suffix(".building")
    temporary.unlink(missing_ok=True)
    db = sqlite3.connect(temporary, uri=True)
    try:
        db.execute("ATTACH DATABASE ? AS full", (f"{db_path.as_uri()}?mode=ro",))
        for table in DASHBOARD_TABLES:
            create = db.execute("SELECT sql FROM full.sqlite_master WHERE type = 'table' AND name = ?",
                                (table,)).fetchone()[0]
            db.execute(create)
            db.execute(f"INSERT INTO main.{table} SELECT * FROM full.{table}")
        db.commit()
        db.execute("DETACH DATABASE full")
        db.execute("VACUUM")
    except BaseException:
        db.close()
        temporary.unlink(missing_ok=True)
        raise
    db.close()
    os.replace(temporary, out_path)
    print(f"Built {out_path} ({out_path.stat().st_size / 1e6:,.1f} MB)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build the HigherEd Health database.")
    parser.add_argument("--data", default=DEFAULT_DATA, help="folder of IPEDS CSVs (read only)")
    parser.add_argument("--db", default=DEFAULT_DB, help="database file to write")
    parser.add_argument("--dashboard-db", default=DASHBOARD_DB, help="small database for the dashboard")
    parser.add_argument("--dashboard-only", action="store_true",
                        help="rebuild only the dashboard database, from an existing full one")
    args = parser.parse_args()
    if not args.dashboard_only:
        build(args.data, args.db)
    build_dashboard(args.db, args.dashboard_db)
