# HedIntel proof of concept: build spec

Dec 18, 2026 · @Matthew

## Purpose and scope

HedIntel scores the financial health of U.S. private nonprofit colleges on a 0–100 scale from free federal IPEDS data. This spec defines a working proof of concept that can be built in about one week with Claude Code, then shown in a short demo video.

The proof of concept answers one question well: how financially healthy is this college, and why? A user looks up an institution, sees its profile, its composite score and band, the six metric scores behind it, and five-year trends. A user can also ask questions about the data in plain English, and Claude answers by querying the database directly.

| In scope | Out of scope (roadmap) |
| --- | --- |
| Private nonprofit institutions (FASB accounting, IPEDS F2 files) | Public institutions (GASB accounting, F1 files) |
| 4-year, degree-granting (DEGGRANT = 1), active (CYACTIVE = 1) institutions | 2-year and less-than-2-year institutions; for-profits |
| About 5 fiscal years of data already downloaded | Automated downloads of new IPEDS releases |
| Six scored metrics plus a composite score | Peer percentiles, year-over-year score alerts |
| Lookup dashboard and plain-English questions through Claude | Paid API, API keys, customer accounts |
| IPEDS only | IRS 990s, municipal bond disclosures (EMMA), accreditation actions |

Limiting the build to private nonprofits removes the hardest part of the original design: routing every school to one of two accounting standards. It also focuses on the schools most at risk of closing.

## Data sources

All data comes from IPEDS Complete Data Files, already downloaded as CSVs to a Dropbox folder. No paid service or API key is needed. UNITID, the IPEDS institution ID, joins every file and every year.

| IPEDS file | What it supplies | Notes |
| --- | --- | --- |
| HD (institutional characteristics) | Name, location, control, level, Carnegie class, status, closure date | Used to filter to the in-scope schools |
| F2 (finance, FASB) | Revenues, expenses, net assets, debt, endowment | One file per fiscal year |
| EFIA (12-month instructional activity) | Official FTE enrollment, for per-student figures and the enrollment trend | In the Dropbox folder for 2020–2024 |
| EF part A (fall enrollment) | Fall headcount | Context only, not scored. Multiple rows per school; filter to EFALEVEL = 1 |
| EF part D (fall enrollment) | Retention rate, student-to-faculty ratio | Context only, not scored |
| SFA (student financial aid) | Pell share, institutional grant aid | Context only, not scored |
| COST1 / IC\_AY (prices) | Tuition, fees, housing | COST1 exists from 2024; earlier years use IC\_AY |

The most recent IPEDS release is not in the folder yet. The proof of concept uses the latest complete year on hand and labels every screen with its fiscal year.

## Field mapping

These are the only fields the scored metrics need. Canonical names match the IPEDS Master Field Mapping workbook from summer 2026. Rows marked Verify must be checked against the actual files before any code uses them (see Verification).

| Canonical name | IPEDS field | File | Status |
| --- | --- | --- | --- |
| unitid | UNITID | All | Confirmed |
| institution\_name, state, city | INSTNM, STABBR, CITY | HD | Confirmed |
| control | CONTROL (2 = private nonprofit) | HD | Confirmed |
| level | ICLEVEL (1 = 4-year) | HD | Confirmed |
| status, closed\_date | ACT (D = out of business, M = closed in the current year, C = combined with another institution), CLOSEDAT | HD | Confirmed |
| active\_flag | CYACTIVE (1 = active in the current year) | HD | Confirmed |
| degree\_granting | DEGGRANT (1 = degree-granting) | HD | Confirmed |
| carnegie\_institutional\_classification | CARNEGIEIC | HD 2024 only | Confirmed. The field does not exist before 2024, so the 2024 value is used for all years |
| total\_revenues | F2D16 | F2 | Confirmed |
| investment\_income | F2D10 | F2 | Confirmed, with a known limitation (see PRE-03) |
| endowment\_draw | F2H03C, absolute value | F2 | Confirmed. The sign is inconsistent in FY2020–FY2022 |
| total\_expenses | F2E131 | F2 | Confirmed |
| system\_total\_expenses | F2I07 | F2 | Confirmed. Used only to detect SYSTEM\_REPORTING |
| net\_tuition\_revenue | F2D01 | F2 | Confirmed: already net of allowances |
| tuition\_discount\_amount | F2C08 | F2 | Confirmed |
| expendable\_net\_assets | F2I05 | F2 | Confirmed, with the checks in PRE-04 |
| unrestricted\_net\_assets | F2A04 | F2 | Confirmed. Used to check F2I05 |
| temp\_restricted\_net\_assets | F2A05B | F2 | Confirmed. Used to check F2I05 |
| plant\_related\_debt | F2I06 (fallback F2A03A) | F2 | Confirmed |
| endowment\_boy, endowment\_eoy | F2H01, F2H02 | F2 | Confirmed |
| has\_endowment | F2FHA (1 = yes, 2 = no) | F2 | Confirmed |
| hospital\_revenues | F2D13 | F2 | Confirmed |
| fte\_enrollment | FTEUG + FTEGD + FTEDPP | EFIA | Confirmed |
| fall\_total\_headcount | EFTOTLT where EFALEVEL = 1 | EF part A | Confirmed. Context only, not scored |

Two corrections to the summer workbook:

- **Full-time and part-time headcount were mapped to the wrong columns.** The workbook maps EFYTOTLM and EFYTOTLW to full-time and part-time headcount, but those columns are men and women. Do not use them. FTE comes from EFIA instead.
- **Debt fields are not equivalent across accounting standards.** For private nonprofits, use plant-related debt (F2I06), not total long-term debt.

## Metric calculations

Six metrics feed the composite score; two more are shown for context only. Calculations run in this order: pre-processing, then metrics, then scoring. Every result is stored to 4 decimal places, and every ratio returns null (never zero) when its denominator is null or zero.

### Pre-processing

| ID | Value | Formula | Rules |
| --- | --- | --- | --- |
| PRE-01 | fte\_enrollment | FTEUG + FTEGD + FTEDPP from EFIA | Replaces the summer formula (full-time + part-time × 0.333). A blank part counts as zero if at least one part is filled in; otherwise null. Flag FTE\_IMPLAUSIBLY\_LOW if under 100. |
| PRE-02 | net\_tuition\_revenue | F2D01 | F2D01 is already net of allowances (check V2). Flag NEGATIVE\_NET\_TUITION if below zero. |
| PRE-03 | core\_revenues | total\_revenues − investment\_income + endowment\_draw\_used (F2D16 − F2D10 + absolute value of F2H03C, capped at 20% of F2H01) | Removes market gains and losses, but keeps the endowment money spent on operations. A blank draw counts as zero. If the draw is above 20% of the start-of-year endowment, use 20% of F2H01 and flag DRAW\_CAPPED. |
| PRE-04 | expendable\_net\_assets | F2I05, checked against F2A04 and F2A05B | Applied in order: (1) if F2I05 is 0 and F2A04 is not 0, set to null and flag EXPENDABLE\_ZERO\_SUSPECT; (2) if F2I05 is above F2A04 + F2A05B, set it to that total and flag EXPENDABLE\_CAPPED. Negative is valid and serious. |
| PRE-05 | endowment\_boy, endowment\_eoy | F2H01, F2H02 | If F2FHA = 2 (no endowment), set both to $0. Otherwise a blank stays null. |
| PRE-06 | system reporting check | \|F2E131 − F2I07\| ÷ F2I07 | Over 1%: flag SYSTEM\_REPORTING and give no composite score. F2E131 covers one campus while the balance sheet covers the whole system. |

**Known limitation: F2D10 does not mean the same thing at every school.** Most schools appear to report their full investment return, including market gains and losses. Some, such as Wittenberg, appear to report something close to their annual endowment draw, with gains and losses in “other changes in net assets” (F2B03). For those schools, subtracting F2D10 and adding the draw can overstate core revenues. IPEDS has no field that identifies them.

### Scored metrics

| ID | Metric | Formula | Key flags |
| --- | --- | --- | --- |
| MET-01 | Tuition dependence | net\_tuition\_revenue ÷ core\_revenues | Over 0.90: EXTREME\_TUITION\_DEPENDENCY. Hospital revenue over 0: show a context note. |
| MET-02 | Endowment per FTE | endowment\_eoy ÷ fte\_enrollment | Over $500,000: VERY\_HIGH\_ENDOWMENT\_PER\_FTE, check for a data error. |
| MET-04 | Enrollment trend (4-year) | (fte\_this\_year − fte\_earlier\_year) ÷ fte\_earlier\_year, using the longest change available: 4 years, then 3, then 2 | Under −0.20: SEVERE\_ENROLLMENT\_DECLINE. Shorter than 4 years: SHORT\_ENROLLMENT\_TREND. Less than 2 years available: null. |
| MET-06 | Primary reserve ratio | expendable\_net\_assets ÷ total\_expenses | Below 0: NEGATIVE\_EXPENDABLE\_ASSETS. |
| MET-07 | Viability ratio | expendable\_net\_assets ÷ plant\_related\_debt | Debt of 0: NO\_PLANT\_DEBT, scored 100 if expendable\_net\_assets is 0 or more, 0 if negative, and null if it is null. Below 0: NEGATIVE\_VIABILITY\_RATIO. |
| MET-08 | Core operating margin | (core\_revenues − total\_expenses) ÷ core\_revenues | Under −0.10: SEVERE\_OPERATING\_DEFICIT. Three straight years below 0: STRUCTURAL\_DEFICIT. |

### Context metrics (shown, not scored)

| ID | Metric | Formula |
| --- | --- | --- |
| MET-03 | Endowment growth (1-year) | (endowment\_eoy − endowment\_boy) ÷ endowment\_boy |
| MET-09 | Tuition discount rate | F2C08 ÷ (net\_tuition\_revenue + F2C08). Over 0.60: HIGH\_DISCOUNT\_RATE. |
| — | All-in operating margin | (total\_revenues − total\_expenses) ÷ total\_revenues, shown beside MET-08 for comparison |

Three changes from the summer design:

- **The margin and tuition dependence now exclude investment returns but count the endowment draw.** Private nonprofits report investment gains as revenue, so a strong market year could hide an operating deficit. The draw is added back because the expenses it pays for are in the margin.
- **The “5-year” enrollment trend was really a 4-year change.** It compared the most recent fall to the fall four years earlier. It now compares 12-month FTE for the same fiscal year as the finance data, which limits the effect of part-time headcount growth. With five years of data, call it a 4-year trend; a true 5-year change needs six years.
- **The 3-year and 2-year trends are now fallbacks,** not separate metrics. The same score thresholds apply to every length, so a short trend understates a steady long-term decline.

## Scoring engine

Each metric converts to a 0–100 score using the thresholds below, applied top to bottom; the first match wins. The composite score is the weighted average of the six metric scores, rounded half up to a whole number.

| Metric | Weight | Thresholds → score |
| --- | --- | --- |
| MET-01 Tuition dependence | 10% | under 0.30 → 100; under 0.50 → 75; under 0.65 → 60; under 0.80 → 40; under 0.90 → 20; 0.90+ → 5 |
| MET-02 Endowment per FTE | 15% | $100,000+ → 100; $50,000+ → 75; $20,000+ → 50; $5,000+ → 25; above $0 → 10; $0 → 0 |
| MET-04 Enrollment trend | 20% | +5%+ → 100; −2%+ → 75; −10%+ → 50; −20%+ → 25; below −20% → 5 |
| MET-06 Primary reserve ratio | 25% | 0.40+ → 100; 0.20+ → 75; 0.10+ → 50; 0+ → 25; below 0 → 0 |
| MET-08 Core operating margin | 20% | +5%+ → 100; 0%+ → 75; −3%+ → 50; −8%+ → 25; below −8% → 5 |
| MET-07 Viability ratio | 10% | 1.25+ → 100; 0.75+ → 75; 0.40+ → 50; 0+ → 25; below 0 → 0; no debt → 100 if expendable net assets are 0 or more, otherwise 0 |

**Missing data.** Null metric scores are left out, and the remaining weights are rescaled to sum to 100%. With 3–5 metrics available, the score is flagged PARTIAL\_SCORE. With fewer than 3, no composite score is given (INSUFFICIENT\_DATA\_FOR\_SCORE). Schools flagged SYSTEM\_REPORTING get no composite score. Every FY2020 and FY2021 composite is marked partial, because FTE data starts in FY2020 and those years have no enrollment trend.

**Score bands.**

| Composite score | Band |
| --- | --- |
| 75–100 | Strong |
| 55–74 | Adequate |
| 35–54 | Below average |
| 0–34 | At risk |

**Worked example.** Scores of 40, 75, 50, 75, 75 and 75 (in table order) give 4.00 + 11.25 + 10.00 + 18.75 + 15.00 + 7.50 = 66.50, which rounds to 67: Adequate. Round half up; Python’s built-in round() would give 66.

All thresholds and weights live in one configuration file, never inline in code, so a change is made in one place and logged in the change log. Known limitation: scores jump at each threshold (a tuition dependence of 0.649 scores 60; 0.651 scores 40). Smooth scoring by linear interpolation is on the roadmap.

**Known limitation: comparing a partial score with a full score can show a false change.** A partial score reweights the metrics that are left, so a score can move because a metric dropped out, not because the school changed. Baldwin Wallace University falls from 65 (Adequate) in FY2022 to 43 (Below average) in FY2024, but its FY2024 score has no primary reserve or viability ratio. On the four metrics both years share, it falls only from 46 to 43, and is Below average in both.

## Verification

Claude Code runs these checks before writing any scoring code and reports the results in a file, VERIFICATION.md. Building stops if V1–V4 fail. The mapping and formulas were drafted by AI, so nothing is trusted until it matches the real files.

1. **V1: Every field exists.** Confirm each IPEDS field in the mapping appears in each year’s file, with the same meaning. Report any field renamed or missing in any year, especially the restricted-net-asset fields. CARNEGIEIC exists only in 2024, and its 2024 value is used for all years.
2. **V2: Is F2D01 net or gross?** **Passed 2026-12-18: net.** The F2 data dictionary defines F2D01 as net of allowances, and F2C08 exceeds F2D01 at 418 schools in FY2024, which could not happen if F2D01 were gross. Not yet compared with audited financial statements.
3. **V3: FTE source.** Find the official 12-month FTE fields in the EFIA file and confirm their names. If EFIA is not in the Dropbox folder, stop and ask Matthew to download it.
4. **V4: Enrollment total row.** Find the code for the all-students total row in EF part A for each year. Confirm it by checking one school’s total against the College Navigator website.
5. **V5: Spot-check three schools.** Calculate every metric by hand for three schools Matthew knows, and show the inputs and outputs side by side for him to review.
6. **V6: Sanity ranges.** Report how many schools trip each flag. A flag that fires on more than 10% of schools probably points to a mapping error, not a finding.

## Build plan

The build is a Python pipeline that loads the CSVs into one SQLite database file, a Streamlit dashboard that reads it, and a Claude connection that queries it. Every tool is free.

1. **Raw layer.** Load each CSV unchanged into a raw table named for its file and year (for example, raw\_f2\_2023). Nothing here is ever edited, so every number traces back to its source file.
2. **Canonical layer.** Filter to in-scope schools (CONTROL = 2, ICLEVEL = 1, DEGGRANT = 1, CYACTIVE = 1) and build one table, institution\_year, with one row per school per fiscal year using the canonical names.
3. **Metrics layer.** Run PRE-01 to PRE-06, then the metrics, into a metrics table with one row per school per year, plus a flags table (unitid, year, flag, detail).
4. **Scores layer.** Apply the scoring engine from one configuration file (scoring\_config.py) into a scores table: six metric scores, composite score, band.
5. **Dashboard (Streamlit).** A search box by school name. The school page shows its profile, composite score and band, the six metric scores with their raw values, five-year trend lines, and any flags in plain English. A second page lists all schools sortable by score, with filters for state and band.
6. **Claude connection.** Connect Claude to the SQLite file through an open-source SQLite MCP server, read-only, so it can answer questions by writing its own queries. Include a short schema guide (SCHEMA.md) describing each table and column so its queries are accurate.
7. **Hosting.** Deploy the dashboard to Streamlit Community Cloud or Replit, with the database file included.

Rules for Claude Code: write tests for each formula using the worked examples in this spec; never hardcode a threshold outside scoring\_config.py; and stop and ask before changing any formula in this spec.

## Back-test against closed colleges (optional)

**Done 2026-12-20.** 33 of 51 private colleges that closed (65%) were rated Below average or At risk a year or more earlier, versus 20% of schools that stayed open. Full results are in BACKTEST.md.

The back-test asks whether HedIntel would have flagged private colleges before they closed or merged. Build it only after the dashboard works.

1. Find in-scope schools that closed or merged during the years on hand, using ACT (D = out of business, M = closed in the current year, C = combined with another institution) and CLOSEDAT in the HD file.
2. Score each one on its last fiscal year of data that is at least one year before the closure date. Schools often stop reporting in their final year.
3. Compare the band mix of closed schools with the band mix of all schools that stayed open.
4. Report the result in one sentence with its numbers, for example: “X of Y schools that closed were rated Below average or At risk a year earlier, versus Z% of schools that stayed open.”

Report the result as it comes out, including a weak one. A small sample (likely under 50 schools) supports a cautious claim, not proof. Combined schools (ACT = C) are a separate group, since some mergers are strategic rather than distressed.

## Definition of done and demo plan

The proof of concept is done when a viewer can look up any in-scope school, see a score they can trace to its inputs, and watch Claude answer a question from the live database.

- [ ] VERIFICATION.md complete, with V1–V4 passing and V5 spot-checks reviewed by Matthew
- [ ] Every formula has a passing test based on this spec’s worked examples
- [ ] Dashboard deployed at a public link, with school lookup and the sortable list
- [x] Claude answers at least three planned questions correctly from the database. Tested 2026-12-20, then tested again live in Claude Code through the highered-health MCP server the same day, with matching results (QUESTIONS.md)
- [ ] Demo video recorded, 3 minutes or less

**Demo video outline (about 3 minutes)**

| Time | What to show |
| --- | --- |
| 0:00–0:20 | The problem: college closures are rising, and the data to spot risk is public but scattered and hard to use |
| 0:20–1:10 | Look up one school: score, band, the six metrics behind it, trends |
| 1:10–1:50 | Ask Claude two questions, such as “Which private colleges in Ohio had three straight years of core operating deficits?” |
| 1:50–2:30 | How it was built: this written spec, handed to Claude Code, then reviewed; the AI-drafted mapping errors caught in verification |
| 2:30–3:00 | Back-test result if built, then the roadmap in one sentence |

Planned questions should be tested before recording, and their answers checked against the dashboard.

## Roadmap and change log

After the proof of concept, the next steps are, in order: public institutions (GASB accounting), smooth scoring in place of thresholds, peer percentiles by Carnegie class, compare score changes only on the same set of metrics, year-over-year score alerts, additional sources (IRS 990s, EMMA bond disclosures, accreditation actions), and a paid API for lenders, bond analysts, accreditors and grant-makers.

Every change to a formula, threshold or weight is logged here before the code changes.

| Date | Item | Change and reason |
| --- | --- | --- |
| 2026-12-20 | Back-test | No scores change. Run as described, with these details added: the fiscal year end comes from the IPEDS flags file, open schools are weighted to the same mix of fiscal years, and July 1 of the first file coded C stands in for a missing merger date |
| 2026-12-20 | Known limitation: partial scores | No scores change. Documented that comparing a partial score with a full score can show a false change, and added same-metric comparisons to the roadmap |
| 2026-12-20 | Build step 6 | No scores change. Claude reads dashboard.db through mcp-sqlite, opened read-only. Three questions were tested and matched the dashboard (QUESTIONS.md). The School page now shows the context metrics, which this spec lists as shown but not scored |
| 2026-12-20 | Dashboard display | No scores change. Rankings show schools with 500 or more FTE by default, order composite ties by the unrounded weighted average, and order each metric by its score, then its value. Primary reserve and viability ratios above 10 are shown as “10+”, because tiny denominators produce extreme values |
| 2026-12-18 | PRE-03: endowment draw cap | The draw used in core revenues is capped at 20% of the start-of-year endowment (F2H01), flagged DRAW\_CAPPED. Some schools report draws too large to be normal spending, which inflated their core margin |
| 2026-12-18 | Scores: partial years | FY2020 and FY2021 composite scores are marked partial in the scores table, because they have no enrollment trend |
| 2026-12-18 | V6 | Passed. The six flags above 10% were reviewed and accepted as real findings, not mapping errors |
| 2026-12-18 | Decision 1: weights | Primary reserve 15% → 25%, core margin 10% → 20%, enrollment trend stays 20%, endowment per FTE 25% → 15%, tuition dependence 25% → 10%, viability 5% → 10%. Shifts weight toward liquidity and operating results, as in the Department of Education’s financial responsibility test. At the old weights, Wittenberg, which is on accreditor probation, scored only 2 points below Capital. Worked example updated to match |
| 2026-12-18 | Decision 2: PRE-03, MET-01, MET-08 | Core revenues = F2D16 − F2D10 + absolute value of F2H03C. The old formula removed the endowment draw but kept the expenses it pays for. The inconsistent meaning of F2D10 is documented as a known limitation |
| 2026-12-18 | Decision 3: PRE-05, MET-02 | If F2FHA = 2, endowment is $0; otherwise a blank stays null. Schools with no endowment were skipping the metric instead of scoring 0 |
| 2026-12-18 | Decision 4: PRE-04 | F2I05 of 0 with non-zero F2A04 becomes null (EXPENDABLE\_ZERO\_SUSPECT). Values above F2A04 + F2A05B are capped at that total (EXPENDABLE\_CAPPED). Both are reporting errors under the IPEDS definition |
| 2026-12-18 | Decision 5: MET-04 | Uses EFIA FTE instead of fall headcount, over the longest change available from 4 down to 2 years; shorter than 4 is flagged SHORT\_ENROLLMENT\_TREND. Part-time headcount growth was inflating the trend, and earlier years had no trend at all. Fall headcount is now context only |
| 2026-12-18 | Decision 6: restricted revenue | No formula change. F2 does report revenue without donor restrictions separately (F2D162 and related fields); findings are in VERIFICATION.md |
| 2026-12-18 | Decision 7: corrections | Closure codes fixed (D = out of business, M = closed in the current year, C = combined). Pre-FY2020 expendable-assets fallback and its flag removed, since no such data is on hand. Composite scores round half up |
| 2026-12-18 | Decision 8: scope and PRE-06 | Added DEGGRANT = 1 and CYACTIVE = 1 to the filter. Schools where F2E131 and F2I07 differ by more than 1% are not scored (SYSTEM\_REPORTING), because campus expenses are paired with a system-wide balance sheet |
| 2026-12-18 | Decision 9: MET-07 | With no debt, score 100 only if expendable net assets are 0 or more; otherwise 0. Null if expendable net assets are null |
| 2026-12-18 | Decision 10: CARNEGIEIC and V2 | The 2024 CARNEGIEIC value is used for all years. V2 marked passed on the dictionary and data evidence: F2D01 is net, which settles the pending PRE-02 entry below |
| 2026-12-18 | Scope | Limited to private nonprofit 4-year institutions for the proof of concept |
| 2026-12-18 | PRE-01 FTE | Official EFIA FTE replaces the calculated formula; the summer mapping used men and women columns as full-time and part-time |
| 2026-12-18 | PRE-02 Net tuition | Pending check V2 on whether F2D01 is already net |
| 2026-12-18 | PRE-03, MET-01, MET-08 | Investment returns removed from revenue for tuition dependence and margin |
| 2026-12-18 | MET-04 / MET-05 | “5-year” trend relabeled as a 4-year change; 3-year trend kept as fallback |
| Summer 2026 | All | v1.0: metrics, thresholds and weights first defined |
