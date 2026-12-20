# HigherEd Health

HigherEd Health scores the financial health of U.S. private nonprofit 4-year colleges from 0 to 100, using free federal data. For each school and year it calculates six financial metrics, combines them into one score and band, and flags warning signs such as repeated operating deficits or shrinking enrollment. Every score can be traced back to the figures the school reported. This is a proof of concept covering fiscal years 2020–2024. The data pipeline and scoring are built; the dashboard is not built yet.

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

**The IPEDS data files and the database are not included in this repository.** To download the files, go to [IPEDS: Use the Data](https://nces.ed.gov/ipeds/use-the-data) and choose Complete Data Files. NCES has a [help page](https://nces.ed.gov/ipeds/help/complete-data-files) for that tool.

The pipeline needs these files:

| Survey file | Files |
| --- | --- |
| Institutional characteristics (HD) | `hd2020` to `hd2024` |
| Finance, FASB (F2) | `f1920_f2`, `f2021_f2`, `f2122_f2`, `f2223_f2`, `f2324_f2` |
| 12-month instructional activity (EFIA) | `efia2020` to `efia2024` |
| Fall enrollment, part A (EF) | `ef2020a` to `ef2024a` |

Some downloads contain both an original file and a revised one ending in `_rv`. Keep only the `_rv` version.

## Rebuild the database

You need Python 3. It was built and tested on 3.13, and there are no other packages to install.

1. Unzip the CSV files into one folder. Subfolders are fine.
2. In `build_database.py`, set `DEFAULT_DATA` to that folder.
3. Run:

```
python build_database.py
```

This creates `highered_health.db`, a SQLite database, in the project folder. The CSV files are only read, never changed.

## Run the tests

```
python -m unittest
```

The tests check every formula against three schools whose results were verified separately: Kenyon College, Capital University and Wittenberg University. If the database has been built, they also check it against the source files and the verified results. Those database checks expect the same IPEDS releases used here, so newer revisions may cause differences.

## More detail

- [SPEC.md](SPEC.md): every formula, threshold and weight, with a change log
- [VERIFICATION.md](VERIFICATION.md): how the data and formulas were checked, with results and known problems

All thresholds and weights are in `scoring_config.py`.
