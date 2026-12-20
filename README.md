# HigherEd Health

HigherEd Health scores the financial health of U.S. private nonprofit 4-year colleges from 0 to 100, using free federal data. For each school and year it calculates six financial metrics, combines them into one score and band, and flags warning signs such as repeated operating deficits or shrinking enrollment. Every score can be traced back to the figures the school reported. This is a proof of concept covering fiscal years 2020–2024. It includes the data pipeline, the scoring, a Streamlit dashboard and a read-only connection that lets Claude answer questions from the database.

## How the score works

Each metric earns 0–100 points. The composite score is their weighted average.

| Metric | Weight | What it asks |
| --- | ---: | --- |
| Primary reserve ratio | 25% | How long could the school run on its spendable reserves? |
| Core operating margin | 20% | Does it cover its costs without relying on market gains? |
| Enrollment trend | 20% | Is full-time equivalent enrollment growing or shrinking over 4 years? |
| Endowment per student | 15% | How much endowment backs each full-time equivalent student? |
| Tuition dependence | 10% | How much of its core revenue comes from tuition? |
| Viability ratio | 10% | Could its spendable reserves cover its building debt? |

| Score | Band |
| --- | --- |
| 75–100 | Strong |
| 55–74 | Adequate |
| 35–54 | Below average |
| 0–34 | At risk |

If a metric is missing, the others are reweighted and the score is marked partial. All FY2020 and FY2021 scores are partial, because there isn't enough earlier data for an enrollment trend.

Scores reflect what schools reported to the government, including any reporting errors. They are not audited and are not a prediction that a school will close.

## Data source

All data comes from [IPEDS](https://nces.ed.gov/ipeds/), the U.S. Department of Education's annual survey of colleges.

**The IPEDS data files and the full database are not included in this repository.** Only `dashboard.db` is: a small database with the scores and the figures behind them, which the dashboard reads. You only need the IPEDS files to rebuild it. To download the files, go to [IPEDS: Use the Data](https://nces.ed.gov/ipeds/use-the-data) and choose Complete Data Files. NCES has a [help page](https://nces.ed.gov/ipeds/help/complete-data-files) for that tool.

The pipeline needs these files:

| Survey file | Files |
| --- | --- |
| Institutional characteristics (HD) | `hd2020` to `hd2024` |
| Finance, FASB (F2) | `f1920_f2`, `f2021_f2`, `f2122_f2`, `f2223_f2`, `f2324_f2` |
| 12-month instructional activity (EFIA) | `efia2020` to `efia2024` |
| Fall enrollment, part A (EF) | `ef2020a` to `ef2024a` |

Some downloads contain both an original file and a revised one ending in `_rv`. Keep only the `_rv` version.

## Rebuild the database

You need Python 3. It was built and tested on 3.13. Building the database needs no other packages.

1. Unzip the CSV files into one folder. Subfolders are fine.
2. In `build_database.py`, set `DEFAULT_DATA` to that folder.
3. Run:

```
python build_database.py
```

This creates two SQLite databases in the project folder: `highered_health.db`, with everything (about 350 MB), and `dashboard.db`, a small copy without the raw tables (about 5 MB). The CSV files are only read, never changed.

## Run the dashboard

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py --server.address localhost
```

The last option keeps the dashboard private to your computer. Then open http://localhost:8501. On Mac or Linux, use `.venv/bin/python` instead.

## Ask Claude questions about the data

`.mcp.json` connects Claude Code to `dashboard.db` through [mcp-sqlite](https://github.com/panasenco/mcp-sqlite), an open-source Python server that opens the database read-only. Set up the dashboard above first, then install the server:

```
.venv\Scripts\python -m pip install -r requirements-claude.txt
```

Open this folder in Claude Code, approve the `highered-health` server when asked, and ask a question in plain English. On Mac or Linux, change the command in `.mcp.json` to `.venv/bin/python`.

Queries can't change `dashboard.db`. The server doesn't block two SQLite commands, `VACUUM INTO` and `ATTACH`, that can create a new file elsewhere, so refuse any query that uses them.

`SCHEMA.md` describes every table, column and flag. Claude gets the same descriptions through `mcp_metadata.json`, so rebuild that after editing the guide: `python build_mcp_metadata.py`.

## Run the tests

```
.venv\Scripts\python -m unittest
```

Plain `python -m unittest` also works, but skips the dashboard page and Claude connection tests if their packages aren't installed.

The tests check every formula against three schools whose results were verified separately: Kenyon College, Capital University and Wittenberg University. If the database has been built, they also check it against the source files and the verified results. Those database checks expect the same IPEDS releases used here, so newer revisions may cause differences.

## More detail

- [SPEC.md](SPEC.md): every formula, threshold and weight, with a change log
- [SCHEMA.md](SCHEMA.md): every database table, column and flag
- [QUESTIONS.md](QUESTIONS.md): questions tested through Claude, with the SQL and answers
- [BACKTEST.md](BACKTEST.md): how colleges that closed had scored a year or more earlier. Rerun it with `python backtest.py`, which needs the full database
- [VERIFICATION.md](VERIFICATION.md): how the data and formulas were checked, with results and known problems

All thresholds and weights are in `scoring_config.py`.
