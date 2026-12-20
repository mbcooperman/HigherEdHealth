# Schema guide for dashboard.db

This guide describes every table and column in `dashboard.db`, so that questions about the data turn into correct queries. The formulas and the reasons behind them are in [SPEC.md](SPEC.md).

`mcp_metadata.json` gives Claude the same descriptions through the database connection. It is generated from this file: after editing this file, run `python build_mcp_metadata.py`.

## Rules for querying

- **One row per school per fiscal year.** institution_year, metrics and scores all use the key (unitid, fiscal_year). flags has one row per flag raised. Always join on both unitid and fiscal_year.
- **Coverage.** Fiscal years 2020 to 2024. Every school in the database is an active, degree-granting, private nonprofit 4-year U.S. institution, so no filter is needed for that. Some schools are not in every year.
- **Identify schools by unitid.** Names change between years. Look up the unitid by name first, then use it.
- **Leave out multi-campus mismatches.** When metrics.system_reporting = 1, the metrics are filled in but unreliable, because campus expenses are paired with a system-wide balance sheet. Add system_reporting = 0 to any query on metrics. These rows have no scores.
- **NULL means unknown, never zero.** A school with a NULL metric can't be said to pass or fail a test on it.
- **Ratios are fractions.** 0.25 means 25%, and a margin of -0.05 means -5%. Dollar columns are whole dollars.
- **FY2020 and FY2021 composite scores are always partial** (scores.is_partial = 1), because no enrollment trend exists before FY2022. Don't compare them directly with later years. Some later scores are partial too.
- **FY2024 finance data is a provisional release** and may be revised.
- **Two columns are called status.** institution_year.status is the IPEDS operating status. scores.status says whether the school was scored.
- **Use the _used columns in metrics for analysis.** They include the corrections in SPEC.md. The columns in institution_year hold the reported figures.
- **Very small schools can have extreme figures.** The dashboard's Rankings page shows only schools with fte_enrollment of 500 or more by default. Say so if you apply or skip that filter.
- **The dashboard shows ratios above 10 as "10+".** The database keeps the actual value.

## institution_year

Reported figures from IPEDS: one row per school per fiscal year. Dollar figures come from the F2 finance file and are NULL when the school has no finance data for the year.

| Column | Meaning |
| --- | --- |
| unitid | IPEDS ID of the school. Part of the key |
| fiscal_year | Fiscal year, 2020 to 2024. FY2024 is the 2023-24 finance year. Part of the key |
| institution_name | School name as reported that year. Can change between years |
| city | City |
| state | Two-letter state or territory code, such as OH or PR |
| control | Always 2, private nonprofit |
| level | Always 1, 4-year or above |
| degree_granting | Always 1, grants degrees |
| active_flag | Always 1, active that year |
| status | IPEDS operating status: A = active, N = new that year, R = restored that year, M = closed that year but still has data |
| closed_date | Date the school closed, as text in MM/DD/YYYY form. NULL if it hasn't closed |
| carnegie_institutional_classification | 2025 Carnegie Institutional Classification code. The field exists only in the 2024 file, so that value is used for every year. NULL if the school isn't in the 2024 file. See the code list below |
| has_finance_data | 1 if the school has an F2 finance record for the year, otherwise 0 |
| has_endowment | Text: '1' = has an endowment, '2' = has none. NULL without finance data |
| total_revenues | Total revenues and investment return (F2D16), including market gains and losses |
| investment_income | Investment return (F2D10). Most schools report full gains and losses, but some report only about what they spend |
| endowment_draw | Endowment money spent on operations (F2H03C), as a positive number, before the 20% cap. NULL if not reported |
| total_expenses | Total expenses (F2E131) |
| system_total_expenses | Total expenses from the school's financial statements (F2I07). Used only to detect multi-campus mismatches |
| net_tuition_revenue | Tuition and fees after discounts (F2D01) |
| tuition_discount_amount | Discounts and aid applied to tuition and fees (F2C08) |
| expendable_net_assets | Spendable reserves as reported (F2I05). For analysis, use metrics.expendable_net_assets_used |
| unrestricted_net_assets | Net assets without donor restrictions (F2A04) |
| temp_restricted_net_assets | Net assets with temporary donor restrictions (F2A05B) |
| plant_related_debt | Debt on property, plant and equipment (F2I06, or F2A03A if blank). 0 means no debt |
| endowment_boy | Endowment at the start of the fiscal year, as reported (F2H01) |
| endowment_eoy | Endowment at the end of the fiscal year, as reported (F2H02) |
| hospital_revenues | Hospital revenue (F2D13) |
| fte_undergraduate | 12-month full-time equivalent (FTE) undergraduates (FTEUG) |
| fte_graduate | 12-month FTE graduate students (FTEGD) |
| fte_professional_practice | 12-month FTE professional practice doctoral students, such as law and medicine (FTEDPP) |
| fall_total_headcount | Fall headcount, all students (EFTOTLT). Context only, not used in any score |

Carnegie codes used in `carnegie_institutional_classification`:

| Code | Classification |
| --- | --- |
| -2 | Not classified |
| 1, 2, 3 | Mixed Associate: Large, Medium, Small |
| 4 | Mixed Associate/Baccalaureate |
| 5 | Mixed Baccalaureate |
| 6, 7, 8 | Mixed Undergraduate/Graduate-Doctorate: Large, Medium, Small |
| 9, 10 | Mixed Undergraduate/Graduate-Master's: Large/Medium, Small |
| 11, 12 | Professions-focused Associate: Large/Medium, Small |
| 13 | Professions-focused Associate/Baccalaureate |
| 14, 15 | Professions-focused Baccalaureate: Medium, Small |
| 16, 17, 18 | Professions-focused Undergraduate/Graduate-Doctorate: Large, Medium, Small |
| 19, 20 | Professions-focused Undergraduate/Graduate-Master's: Large/Medium, Small |
| 21 to 31 | Special Focus: 21 Applied and Career Studies; 22 Arts and Sciences; 23 Arts, Music, and Design; 24 Business; 25 Graduate Studies; 26 Law; 27 Medical Schools and Centers; 28 Nursing; 29 Other Health Professions; 30 Technology, Engineering, and Sciences; 31 Theological Studies |

## metrics

Corrected inputs and calculated metrics: one row per school per fiscal year. Ratios are rounded to 4 decimals and are NULL when an input is missing or the denominator is 0. Filter on system_reporting = 0.

| Column | Meaning |
| --- | --- |
| unitid | IPEDS ID of the school. Part of the key |
| fiscal_year | Fiscal year. Part of the key |
| fte_enrollment | 12-month full-time equivalent students: undergraduate + graduate + professional practice. The measure of school size |
| net_tuition_revenue | Tuition and fees after discounts. Same value as in institution_year |
| endowment_draw_used | Endowment draw counted in core revenues, capped at 20% of endowment_boy_used |
| core_revenues | total_revenues - investment_income + endowment_draw_used. Leaves out market gains and losses |
| expendable_net_assets_used | Spendable reserves after corrections. NULL if a reported $0 looks wrong. Capped at unrestricted + temporarily restricted net assets |
| endowment_boy_used | Endowment at the start of the year. $0 if the school says it has none |
| endowment_eoy_used | Endowment at the end of the year. $0 if the school says it has none |
| system_reporting | 1 if campus expenses are paired with a system-wide balance sheet, which makes the metrics unreliable. Otherwise 0 |
| met_01_tuition_dependence | Tuition dependence, scored: net_tuition_revenue / core_revenues. Lower is better |
| met_02_endowment_per_fte | Endowment per student, scored: endowment_eoy_used / fte_enrollment, in dollars |
| met_03_endowment_growth | Change in endowment over the year, as a fraction. Context only, not scored |
| met_04_enrollment_trend | Enrollment trend, scored: change in FTE as a fraction, over met_04_trend_years years. NULL for FY2020 and FY2021 |
| met_04_trend_years | Years the enrollment trend covers: 4, 3 or 2. Uses the longest change available |
| met_06_primary_reserve_ratio | Primary reserve ratio, scored: expendable_net_assets_used / total_expenses. 0.40 means reserves cover about 40% of a year |
| met_07_viability_ratio | Viability ratio, scored: expendable_net_assets_used / plant_related_debt. NULL when there is no debt, which is good news, not missing data. Check institution_year.plant_related_debt = 0 |
| met_08_core_operating_margin | Core operating margin, scored: (core_revenues - total_expenses) / core_revenues. Below 0 is a deficit |
| met_09_tuition_discount_rate | Tuition discount rate: tuition_discount_amount / (net_tuition_revenue + tuition_discount_amount). Context only, not scored |
| all_in_operating_margin | Margin using total_revenues, including market gains and losses. Context only. Use met_08_core_operating_margin for "operating margin" questions |

There is no met_05. It was a separate 3-year trend in an earlier design and is now part of met_04.

## scores

Points, composite score and band: one row per school per fiscal year. Schools without a score have a row with a NULL composite_score and band.

| Column | Meaning |
| --- | --- |
| unitid | IPEDS ID of the school. Part of the key |
| fiscal_year | Fiscal year. Part of the key |
| score_tuition_dependence | Points for met_01, 0 to 100. Weight 10% |
| score_endowment_per_fte | Points for met_02, 0 to 100. Weight 15% |
| score_enrollment_trend | Points for met_04, 0 to 100. Weight 20%. NULL for FY2020 and FY2021 |
| score_primary_reserve | Points for met_06, 0 to 100. Weight 25% |
| score_viability | Points for met_07, 0 to 100. Weight 10%. A school with no building debt gets 100, or 0 if its reserves are negative |
| score_core_margin | Points for met_08, 0 to 100. Weight 20% |
| metrics_available | How many of the six metrics could be scored |
| weighted_average | Unrounded composite score. Use it to rank schools, because it breaks ties |
| composite_score | Composite score, 0 to 100: the weighted average of the available points, rounded half up. NULL if not scored |
| band | 'Strong' (75-100), 'Adequate' (55-74), 'Below average' (35-54) or 'At risk' (0-34). NULL if not scored |
| is_partial | 1 if the score leaves out at least one metric. 0 for complete scores and for schools with no score |
| status | 'COMPLETE', 'PARTIAL_SCORE', 'INSUFFICIENT_DATA_FOR_SCORE' (fewer than 3 metrics) or 'SYSTEM_REPORTING'. The last two have no score |
| status_reason | Why the score is partial or missing. NULL when complete |

## flags

One row per flag raised for a school in a fiscal year. No row means the flag wasn't raised, which can also mean the data was missing.

| Column | Meaning |
| --- | --- |
| unitid | IPEDS ID of the school. Part of the key |
| fiscal_year | Fiscal year the flag applies to. Part of the key |
| flag | Flag name. Part of the key |
| detail | The figures behind the flag, as text |

A SYSTEM_REPORTING school gets no other flags that year.

| Flag | Type | Raised when |
| --- | --- | --- |
| STRUCTURAL_DEFICIT | Warning | Core operating margin is below 0 this year and in each of the 2 years before. All 3 years must have data, so it starts in FY2022 |
| SEVERE_OPERATING_DEFICIT | Warning | Core operating margin is below -10% |
| SEVERE_ENROLLMENT_DECLINE | Warning | Enrollment trend is below -20% |
| NEGATIVE_EXPENDABLE_ASSETS | Warning | Spendable reserves, and so the primary reserve ratio, are below 0 |
| NEGATIVE_VIABILITY_RATIO | Warning | The school has building debt and its spendable reserves are below 0 |
| EXTREME_TUITION_DEPENDENCY | Warning | Tuition is more than 90% of core revenues |
| HIGH_DISCOUNT_RATE | Warning | Tuition discount rate is above 60% |
| NEGATIVE_NET_TUITION | Warning | Tuition after discounts is below $0. Probably a reporting error. No school has this flag in the current data |
| FTE_IMPLAUSIBLY_LOW | Data note | Fewer than 100 FTE students, so per-student figures can swing widely |
| VERY_HIGH_ENDOWMENT_PER_FTE | Data note | Endowment is above $500,000 per FTE student. May be real or a reporting error |
| NO_PLANT_DEBT | Context | The school reports $0 of building debt, so it has no viability ratio |
| HOSPITAL_REVENUE_NOTE | Context | The school has hospital revenue, which makes it look less dependent on tuition |
| SHORT_ENROLLMENT_TREND | Context | The enrollment trend covers fewer than 4 years, so it may understate a long decline |
| EXPENDABLE_ZERO_SUSPECT | Data correction | The school reported $0 of spendable reserves but has other unrestricted net assets. The zero is treated as NULL |
| EXPENDABLE_CAPPED | Data correction | Reported spendable reserves were above the school's own net assets, so they were capped |
| DRAW_CAPPED | Data correction | The reported endowment draw was above 20% of the starting endowment, so it was capped |
| PARTIAL_SCORE | Score status | The composite score leaves out at least one metric |
| INSUFFICIENT_DATA_FOR_SCORE | Score status | Fewer than 3 metrics were available, so there is no composite score |
| SYSTEM_REPORTING | Score status | Campus expenses and system expenses differ by more than 1%, so the school isn't scored |

## Example query

Scored Ohio schools in FY2024, best first:

```sql
SELECT i.institution_name, s.composite_score, s.band, m.fte_enrollment
FROM scores s
JOIN institution_year i USING (unitid, fiscal_year)
JOIN metrics m USING (unitid, fiscal_year)
WHERE fiscal_year = 2024 AND i.state = 'OH' AND s.composite_score IS NOT NULL
ORDER BY s.weighted_average DESC, i.institution_name;
```
