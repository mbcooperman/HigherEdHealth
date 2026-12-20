# HigherEd Health: verification results

Updated 2026-12-18 after the ten spec decisions. V5 and V6 were re-run on the updated `SPEC.md`. An endowment draw cap was then added before closing V6. The original results are kept in full at the bottom.

## Before and after

**Composite score and band, FY2024**

| School | Before | After |
| --- | ---: | ---: |
| Kenyon | 94, Strong | **93, Strong** |
| Capital | 50, Below average | **54, Below average** |
| Wittenberg | 48, Below average | **34, At risk** |

**Flag rates, FY2024**

| Flag (FY2024) | Before | After | Schools, after | Over 10%? |
| --- | ---: | ---: | ---: | ---: |
| NO_PLANT_DEBT | 28.0% | **28.2%** | 417 of 1,480 | **Yes** |
| SEVERE_OPERATING_DEFICIT | 39.8% | **21.7%** | 333 of 1,535 | **Yes** |
| SEVERE_ENROLLMENT_DECLINE | 15.5% | **20.0%** | 304 of 1,517 | **Yes** |
| STRUCTURAL_DEFICIT | 33.7% | **15.8%** | 240 of 1,518 | **Yes** |
| HIGH_DISCOUNT_RATE | 12.4% | **12.4%** | 190 of 1,531 | **Yes** |
| FTE_IMPLAUSIBLY_LOW | 11.5% | **11.6%** | 177 of 1,529 | **Yes** |
| EXPENDABLE_CAPPED | new flag | **9.1%** | 134 of 1,480 | No |
| EXPENDABLE_ZERO_SUSPECT | new flag | **7.8%** | 116 of 1,480 | No |
| EXTREME_TUITION_DEPENDENCY | 8.0% | **7.2%** | 111 of 1,535 | No |
| NEGATIVE_VIABILITY_RATIO | 5.3% | **6.0%** | 61 of 1,021 | No |
| VERY_HIGH_ENDOWMENT_PER_FTE | 7.0% | **5.8%** | 88 of 1,529 | No |
| NEGATIVE_EXPENDABLE_ASSETS | 4.4% | **5.4%** | 74 of 1,364 | No |
| Hospital revenue note | 2.1% | **2.1%** | 32 of 1,535 | No |
| SHORT_ENROLLMENT_TREND | 0.6% | **1.2%** | 18 of 1,517 | No |
| SYSTEM_REPORTING | new flag | **0.7%** | 11 of 1,546 | No |
| NEGATIVE_NET_TUITION | 0.0% | **0.0%** | 0 of 1,535 | No |

"Before" is the first run on the old spec. Percentages are of schools that have the metric. After the update, the 11 SYSTEM_REPORTING schools are left out of the other flags' counts, since they aren't scored. SHORT_ENROLLMENT_TREND's "before" is the old 3-year fallback.

## Status

| Check | Result | In one line |
| --- | --- | --- |
| V1 Fields exist | **Pass** | Resolved by using the 2024 `CARNEGIEIC` value for all years. |
| V2 F2D01 net or gross | **Pass** | Net, based on the dictionary and the data, by your decision. Not compared with audited statements. |
| V3 FTE source | **Pass** | No change. |
| V4 Enrollment total row | **Pass** | No change. Fall headcount is now context only. |
| V5 Three schools | **Pass** | Re-run on the updated spec. Reviewed and approved by Matthew on 2026-12-18. |
| V6 Sanity ranges | **Pass** | Six flags exceed 10%. Reviewed and accepted by Matthew on 2026-12-18 as real findings, not mapping errors. |

## Endowment draw cap (added before closing V6)

The endowment draw counted in core revenues is now capped at 20% of the start-of-year endowment (`F2H01`). Schools above the cap are flagged DRAW_CAPPED.

**Kenyon, Capital and Wittenberg: no change.** Their composite scores, and the unrounded averages behind them, are identical in all five years.

| School | Draw ÷ start-of-year endowment, FY2024 | Highest, FY2020–FY2024 | FY2024 score before cap | After cap |
| --- | ---: | ---: | ---: | ---: |
| Kenyon | 4.6% | 5.8% | 93 | 93 |
| Capital | 3.9% | 4.5% | 54 | 54 |
| Wittenberg | 15.9% | 15.9% | 34 | 34 |

**Schools affected**

| | FY2020 | FY2021 | FY2022 | FY2023 | FY2024 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Flagged DRAW_CAPPED | 25 | 19 | 10 | 37 | 35 |
| Composite score changed | 9 | 4 | 3 | 18 | 18 |
| Band changed | 5 | 1 | 0 | 3 | 10 |

- The FY2024 count is 35, not the 38 mentioned below, because that check compared the draw with the year-end endowment.
- One of the 35 reports a start-of-year endowment of $0, so its whole draw is excluded.
- The largest FY2024 change is Cambridge College, whose score falls from 64 to 41 as its core margin goes from +30% to −33%.
- Two accepted flag rates move slightly in FY2024: SEVERE_OPERATING_DEFICIT from 21.7% to 22.0% (338 schools) and STRUCTURAL_DEFICIT from 15.8% to 16.3% (248 schools). No other flag rate changes.
- FY2024 bands after the cap: 536 Strong, 567 Adequate, 299 Below average, 130 At risk, 14 not scored.

The tables elsewhere in this report were produced before the cap.

## What the changes did

- **Capital and Wittenberg now separate clearly.** The gap went from 2 points to 20. Almost all of that comes from the new weights: they alone, on the old formulas, give Capital 52 and Wittenberg 34. The formula changes alone, on the old weights, give 55 and 48.
- **The core margin no longer works against endowed schools.** Severe deficits fell from 39.8% to 21.7% of schools. They are now least common at schools with the largest endowments, not most common.
- **Kenyon's enrollment growth is now realistic.** Its trend is +3.3%, down from +39.3%, because FTE is barely affected by the new part-time students.
- **Nationally, 611 of 1,532 schools changed band,** 402 of them upward. The median score went from 63 to 67.

| Band, FY2024 | Before | After |
| --- | ---: | ---: |
| Strong | 401 | 537 |
| Adequate | 647 | 572 |
| Below average | 392 | 296 |
| At risk | 106 | 127 |
| Not scored | 0 | 14 |

The 14 unscored schools are the 11 flagged SYSTEM_REPORTING and 3 with too little data.

## Things to know before building

1. **Two of the three scores sit next to a band edge.** Wittenberg's weighted average is 33.50, which rounds to 34; Below average starts at 35. Capital's 54 is one point short of Adequate.
2. **Wittenberg's score swings from 95 in FY2021 to 27 in FY2023.** Most of this is its reported expendable net assets falling from $89.4M to −$0.4M, which looks partly like a change in how it was calculated. FY2021 also has no enrollment trend, and an unusually large $18.2M endowment draw lifts its core margin. Trend lines on the dashboard will show swings like this.
3. **FY2020 and FY2021 scores aren't comparable with later years.** They have no enrollment trend, so every one is a PARTIAL_SCORE. FY2022 uses a 2-year change and FY2023 a 3-year change, against the same thresholds.
4. **Schools with a suspect zero are scored without any liquidity metric.** For 116 schools, both the reserve and viability metrics are now null, 35% of the weight. The effect on scores is small (a median of 44, against 43 if the zeros were real), but these scores rest on less evidence.
5. **Some endowment draws look wrong.** 38 schools report a draw above 20% of their year-end endowment. Cambridge College reports $28.5M against a $15.5M endowment, which gives it a +30% core margin. *Resolved by the draw cap above.*
6. **The `F2D10` limitation doesn't change Wittenberg's margin score.** Even with no adjustment at all, its margin is −36.9%, which also scores 5. Other schools could be affected, and IPEDS has no field to identify them.
7. **23 parent campuses are still scored.** Their expense figures agree, so the 1% rule passes them, but their endowment may still be divided by one campus's FTE.

**How I read the decisions where the wording left room**

- A blank endowment draw counts as zero.
- With no debt and null expendable net assets, viability is null rather than 100. This affects 74 schools.
- The 1% difference is measured against `F2I07`. Every school it catches, in all five years, is a parent campus.
- The flag for trends shorter than 4 years is named SHORT_ENROLLMENT_TREND. Score thresholds are the same for every length.
- The spec's worked example was recalculated for the new weights, and now tests round-half-up (66.50 → 67).

## V5 re-run: three schools side by side

All three pass the new scope filter, and none is flagged SYSTEM_REPORTING.

### Inputs, FY2024

| Input | Kenyon (203535) | Capital (201548) | Wittenberg (206525) |
| --- | ---: | ---: | ---: |
| F2D01 net tuition | 65,559,051 | 39,778,769 | 16,616,744 |
| F2D16 total revenues | 243,454,854 | 75,316,787 | 41,907,071 |
| F2D10 investment return | 82,360,072 | 14,878,694 | 7,898,868 |
| F2H03C endowment draw, as reported | −25,805,675 | −5,161,766 | −16,354,739 |
| F2E131 total expenses | 146,504,274 | 79,268,413 | 57,352,587 |
| F2I07 system total expenses | 146,504,274 | 79,268,413 | 57,352,587 |
| F2FHA has endowment (1 = yes) | 1 | 1 | 1 |
| F2H02 endowment, end of year | 626,603,453 | 140,653,264 | 96,621,956 |
| F2I05 expendable net assets, as reported | 394,455,013 | 174,614,633 | 472,074 |
| F2A04 unrestricted net assets | 429,848,959 | 96,487,489 | 29,745,548 |
| F2A05B temporarily restricted net assets | 197,363,759 | 45,779,478 | 20,060,305 |
| F2I06 plant-related debt | 260,303,093 | 38,227,073 | 37,696,067 |
| EFIA FTE, FY2020 | 1,939 | 3,384 | 1,638 |
| EFIA FTE, FY2021 | 1,858 | 2,998 | 1,547 |
| EFIA FTE, FY2022 | 2,057 | 2,783 | 1,310 |
| EFIA FTE, FY2023 | 2,068 | 2,622 | 1,330 |
| EFIA FTE, FY2024 | 2,002 | 2,448 | 1,343 |

### Calculated values, FY2024

| Value, before → after | Kenyon | Capital | Wittenberg |
| --- | ---: | ---: | ---: |
| PRE-03 Core revenues | 161,094,782 → **186,900,457** | 60,438,093 → **65,599,859** | 34,008,203 → **50,362,942** |
| PRE-04 Expendable net assets | 394,455,013 → **394,455,013** | 174,614,633 → **142,266,967** | 472,074 → **472,074** |
| MET-01 Tuition dependence | 0.4070 → **0.3508** | 0.6582 → **0.6064** | 0.4886 → **0.3299** |
| MET-02 Endowment per FTE | 312,989 → **312,989** | 57,456 → **57,456** | 71,945 → **71,945** |
| MET-04 Enrollment trend | 0.3926 → **0.0325** | −0.2507 → **−0.2766** | −0.1364 → **−0.1801** |
| MET-06 Primary reserve ratio | 2.6924 → **2.6924** | 2.2028 → **1.7947** | 0.0082 → **0.0082** |
| MET-08 Core operating margin | 0.0906 → **0.2161** | −0.3116 → **−0.2084** | −0.6864 → **−0.1388** |
| MET-07 Viability ratio | 1.5154 → **1.5154** | 4.5678 → **3.7216** | 0.0125 → **0.0125** |

Tuition dependence changes only because core revenues changed. Endowment per FTE is the same.

### Scores, FY2024

| Score, before → after | Kenyon | Capital | Wittenberg |
| --- | ---: | ---: | ---: |
| MET-01 Tuition dependence (25% → 10%) | 75 → **75** | 40 → **60** | 75 → **75** |
| MET-02 Endowment per FTE (25% → 15%) | 100 → **100** | 75 → **75** | 75 → **75** |
| MET-04 Enrollment trend (20% → 20%) | 100 → **75** | 5 → **5** | 25 → **25** |
| MET-06 Primary reserve ratio (15% → 25%) | 100 → **100** | 100 → **100** | 25 → **25** |
| MET-08 Core operating margin (10% → 20%) | 100 → **100** | 5 → **5** | 5 → **5** |
| MET-07 Viability ratio (5% → 10%) | 100 → **100** | 100 → **100** | 25 → **25** |
| Weighted average | 93.75 → **92.50** | 50.25 → **54.25** | 48.00 → **33.50** |
| Composite | 94 → **93** | 50 → **54** | 48 → **34** |

**Flags raised**

- **Kenyon:** none.
- **Capital:** SEVERE_OPERATING_DEFICIT, SEVERE_ENROLLMENT_DECLINE, EXPENDABLE_CAPPED. It no longer trips STRUCTURAL_DEFICIT, because its FY2022 core margin is now slightly positive (+0.6%).
- **Wittenberg:** SEVERE_OPERATING_DEFICIT, STRUCTURAL_DEFICIT, HIGH_DISCOUNT_RATE.

### Arithmetic written out, FY2024

**Kenyon**

- Core revenues: 243,454,854 − 82,360,072 + 25,805,675 = 186,900,457
- Expendable net assets: ceiling is 429,848,959 + 197,363,759 = 627,212,718; reported 394,455,013, so used as reported
- Tuition dependence: 65,559,051 ÷ 186,900,457 = 0.3508
- Endowment per FTE: 626,603,453 ÷ 2,002 = $312,988.74
- Enrollment trend: (2,002 − 1,939) ÷ 1,939 = 0.0325
- Primary reserve: 394,455,013 ÷ 146,504,274 = 2.6924
- Core margin: (186,900,457 − 146,504,274) ÷ 186,900,457 = 0.2161
- Viability: 394,455,013 ÷ 260,303,093 = 1.5154
- Composite: 10% × 75 + 15% × 100 + 20% × 75 + 25% × 100 + 20% × 100 + 10% × 100 = 92.50, rounds to 93

**Capital**

- Core revenues: 75,316,787 − 14,878,694 + 5,161,766 = 65,599,859
- Expendable net assets: ceiling is 96,487,489 + 45,779,478 = 142,266,967; reported 174,614,633, so capped
- Tuition dependence: 39,778,769 ÷ 65,599,859 = 0.6064
- Endowment per FTE: 140,653,264 ÷ 2,448 = $57,456.40
- Enrollment trend: (2,448 − 3,384) ÷ 3,384 = −0.2766
- Primary reserve: 142,266,967 ÷ 79,268,413 = 1.7947
- Core margin: (65,599,859 − 79,268,413) ÷ 65,599,859 = −0.2084
- Viability: 142,266,967 ÷ 38,227,073 = 3.7216
- Composite: 10% × 60 + 15% × 75 + 20% × 5 + 25% × 100 + 20% × 5 + 10% × 100 = 54.25, rounds to 54

**Wittenberg**

- Core revenues: 41,907,071 − 7,898,868 + 16,354,739 = 50,362,942
- Expendable net assets: ceiling is 29,745,548 + 20,060,305 = 49,805,853; reported 472,074, so used as reported
- Tuition dependence: 16,616,744 ÷ 50,362,942 = 0.3299
- Endowment per FTE: 96,621,956 ÷ 1,343 = $71,944.87
- Enrollment trend: (1,343 − 1,638) ÷ 1,638 = −0.1801
- Primary reserve: 472,074 ÷ 57,352,587 = 0.0082
- Core margin: (50,362,942 − 57,352,587) ÷ 50,362,942 = −0.1388
- Viability: 472,074 ÷ 37,696,067 = 0.0125
- Composite: 10% × 75 + 15% × 75 + 20% × 25 + 25% × 25 + 20% × 5 + 10% × 25 = 33.50, rounds to 34

### Five-year history

**Kenyon**

| Value | FY2020 | FY2021 | FY2022 | FY2023 | FY2024 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Core revenues | 148,518,786 | 120,210,260 | 194,571,352 | 169,367,653 | 186,900,457 |
| Expendable net assets used | 401,831,089 | 412,626,344 | 357,604,205 | 354,123,853 | 394,455,013 |
| FTE | 1,939 | 1,858 | 2,057 | 2,068 | 2,002 |
| Tuition dependence | 0.4304 | 0.3886 | 0.3458 | 0.3944 | 0.3508 |
| Endowment per FTE | 216,142 | 293,715 | 251,340 | 270,916 | 312,989 |
| Enrollment trend | n/a | n/a | 0.0609 (2-year) | 0.0665 (3-year) | 0.0325 (4-year) |
| Primary reserve | 3.4908 | 3.6484 | 2.7166 | 2.5917 | 2.6924 |
| Core margin | 0.2249 | 0.0592 | 0.3234 | 0.1933 | 0.2161 |
| Viability | 1.4956 | 1.5480 | 1.3526 | 1.3474 | 1.5154 |
| **Composite** | **97** | **97** | **98** | **98** | **93** |
| Band | Strong | Strong | Strong | Strong | Strong |

**Capital**

| Value | FY2020 | FY2021 | FY2022 | FY2023 | FY2024 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Core revenues | 77,855,293 | 78,420,720 | 78,548,122 | 77,010,573 | 65,599,859 |
| Expendable net assets used | blank | 165,929,829 | 147,845,357 | 148,725,750 | 142,266,967 |
| FTE | 3,384 | 2,998 | 2,783 | 2,622 | 2,448 |
| Tuition dependence | 0.6098 | 0.5928 | 0.5555 | 0.5449 | 0.6064 |
| Endowment per FTE | 31,752 | 45,673 | 45,062 | 50,002 | 57,456 |
| Enrollment trend | n/a | n/a | −0.1776 (2-year) | −0.2252 (3-year) | −0.2766 (4-year) |
| Primary reserve | n/a | 2.2641 | 1.8934 | 1.9077 | 1.7947 |
| Core margin | 0.0038 | 0.0655 | 0.0059 | −0.0123 | −0.2084 |
| Viability | n/a | 6.1660 | 5.9972 | 3.8779 | 3.7216 |
| **Composite** | **63** | **86** | **69** | **63** | **54** |
| Band | Adequate | Strong | Adequate | Adequate | Below average |

**Wittenberg**

| Value | FY2020 | FY2021 | FY2022 | FY2023 | FY2024 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Core revenues | 48,644,924 | 64,161,040 | 48,228,140 | 51,931,056 | 50,362,942 |
| Expendable net assets used | 59,757,085 | 89,413,889 | 65,976,681 | −350,014 | 472,074 |
| FTE | 1,638 | 1,547 | 1,310 | 1,330 | 1,343 |
| Tuition dependence | 0.4310 | 0.2967 | 0.3523 | 0.2947 | 0.3299 |
| Endowment per FTE | 71,117 | 81,191 | 83,076 | 77,143 | 71,945 |
| Enrollment trend | n/a | n/a | −0.2002 (2-year) | −0.1880 (3-year) | −0.1801 (4-year) |
| Primary reserve | 1.1097 | 1.7216 | 1.1618 | −0.0059 | 0.0082 |
| Core margin | −0.1070 | 0.1905 | −0.1775 | −0.1475 | −0.1388 |
| Viability | 0.8567 | 1.9947 | 1.6354 | −0.0089 | 0.0125 |
| **Composite** | **65** | **95** | **56** | **27** | **34** |
| Band | Adequate | Strong | Adequate | At risk | At risk |

## V6 re-run: sanity ranges

FY2024, 1,546 schools in scope with finance data: 1,352 have all six metrics, 180 are PARTIAL_SCORE, 3 are INSUFFICIENT_DATA_FOR_SCORE, and 11 are SYSTEM_REPORTING.

**The six flags over 10%**

| Flag | Rate | Reading |
| --- | ---: | --- |
| NO_PLANT_DEBT | 28.2% | Plausible. 348 of the 417 schools have under 1,000 FTE. |
| SEVERE_OPERATING_DEFICIT | 21.7% | Looks real. Concentrated in small schools: 37% of those under 200 FTE, 13% of those with 1,000 or more. |
| SEVERE_ENROLLMENT_DECLINE | 20.0% | Looks real, and also heaviest at small schools. Up from 15.5% since the switch to FTE. One likely reason: for most schools FY2020 was largely over before the pandemic, while Fall 2020 was already reduced by it. |
| STRUCTURAL_DEFICIT | 15.8% | Follows from the core margin. Less than half the old rate. |
| HIGH_DISCOUNT_RATE | 12.4% | Looks real. Rising steadily since FY2020. |
| FTE_IMPLAUSIBLY_LOW | 11.6% | Real. Mostly small theological schools. |

**Severe core deficits by endowment size, before and after**

| Endowment per FTE | Before | After | Median core margin, after |
| --- | ---: | ---: | ---: |
| $0 (no endowment) | 30% | 30% | 1.2% |
| Under $5,000 | 32% | 32% | −1.3% |
| $5,000–$19,999 | 29% | 22% | −1.1% |
| $20,000–$49,999 | 37% | 19% | 0.6% |
| $50,000–$99,999 | 46% | 18% | 0.2% |
| $100,000 and over | 60% | 16% | 4.7% |

The "before" figure in the first row also includes a few schools with no endowment figure available.

**Flag rates by year, updated spec**

| Flag | FY2020 | FY2021 | FY2022 | FY2023 | FY2024 |
| --- | ---: | ---: | ---: | ---: | ---: |
| NO_PLANT_DEBT | 24.3% | 26.0% | 27.7% | 27.3% | 28.2% |
| SEVERE_OPERATING_DEFICIT | 13.3% | 7.7% | 10.5% | 20.0% | 21.7% |
| SEVERE_ENROLLMENT_DECLINE | – | – | 13.5% | 18.9% | 20.0% |
| STRUCTURAL_DEFICIT | – | – | 7.9% | 9.2% | 15.8% |
| HIGH_DISCOUNT_RATE | 8.4% | 9.1% | 10.4% | 11.4% | 12.4% |
| FTE_IMPLAUSIBLY_LOW | 11.5% | 11.2% | 11.3% | 11.4% | 11.6% |
| EXPENDABLE_CAPPED | 11.7% | 8.9% | 9.6% | 8.9% | 9.1% |
| EXPENDABLE_ZERO_SUSPECT | 7.5% | 6.5% | 7.7% | 7.8% | 7.8% |
| EXTREME_TUITION_DEPENDENCY | 8.1% | 4.8% | 4.6% | 5.7% | 7.2% |
| NEGATIVE_VIABILITY_RATIO | 4.5% | 2.8% | 4.9% | 5.2% | 6.0% |
| VERY_HIGH_ENDOWMENT_PER_FTE | 4.1% | 5.6% | 4.6% | 5.1% | 5.8% |
| NEGATIVE_EXPENDABLE_ASSETS | 5.0% | 3.2% | 5.2% | 5.1% | 5.4% |
| Hospital revenue note | 2.0% | 2.0% | 2.1% | 2.0% | 2.1% |
| SHORT_ENROLLMENT_TREND | – | – | 100.0% | 100.0% | 1.2% |
| SYSTEM_REPORTING | 0.8% | 0.7% | 0.6% | 0.6% | 0.7% |
| NEGATIVE_NET_TUITION | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

SHORT_ENROLLMENT_TREND is 100% in FY2022 and FY2023 by design, because FTE data starts in FY2020.

## Restricted revenue: what F2 reports (decision 6)

**Yes, F2 reports it separately.** Every revenue line is split into three columns, filled in for every in-scope school in all five years. The three columns always add up to the total.

| Column | Total revenues | Investment return | Releases from restriction | Revenue after releases |
| --- | --- | --- | --- | --- |
| Without donor restrictions | `F2D162` | `F2D102` | `F2D172` | `F2D182` |
| Temporarily restricted | `F2D163` | `F2D103` | `F2D173` | `F2D183` |
| Permanently restricted | `F2D164` | `F2D104` | `F2D174` | `F2D184` |

**How much it matters.** This is restricted revenue other than investment return, as a share of core revenues:

- The median school is at 4.4%. It is over 10% at 450 of 1,535 schools, and over 25% at 119.
- Kenyon is at 29.0% ($54.2M), Capital 8.3% ($5.5M), and Wittenberg −1.3% (−$0.6M).

So Kenyon's +21.6% core margin leans heavily on restricted gifts, and it is the kind of school a change would affect most.

**Two cautions if you change the formula later**

- **Releases are reported unreliably.** A school that spends restricted gifts records the money as a release, so unrestricted revenue needs releases added. But `F2D172` is negative at 139 schools and zero at 614, including 262 that report temporarily restricted revenue. Kenyon's was positive through FY2023, then −$21.4M in FY2024, which looks like a sign error.
- **The endowment draw could be counted twice.** Part of the draw often reaches operations as a release, so adding both `F2H03C` and `F2D172` may overstate revenue.

No formula was changed for this.

---

# First run: original results, kept for comparison

Everything below is the first run, unchanged. It uses the old spec, so its statuses, scores and flag rates are superseded by the results above.

Run on 2026-12-18 against `SPEC.md` (saved in the project folder as `SPEC.md.md`). No formula, threshold or weight was changed, and nothing in the data folder was modified. No pipeline, database or dashboard was built.

## Summary

| Check | Result | In one line |
| --- | --- | --- |
| V1 Fields exist | **Fail** (one display-only field) | `CARNEGIEIC` exists only in 2024. Every field used in scoring is present in all five years. |
| V2 F2D01 net or gross | **Needs my input** | The dictionary says net, and the data agrees. Two audited statements are needed to finish the check. |
| V3 FTE source | **Pass** | FTE = `FTEUG + FTEGD + FTEDPP`, in all five EFIA files. |
| V4 Enrollment total row | **Pass** | `EFALEVEL = 1` in every year. Matches College Navigator for all three schools. |
| V5 Three schools | **Needs my input** | Calculated: Kenyon 94, Capital 50, Wittenberg 48. Ready for review. |
| V6 Sanity ranges | **Needs my input** | Six flags fire on more than 10% of schools. Two of them trace to the core margin formula. |

The V1 failure did not block the other checks, so all six were run. Under the spec, building should still wait until V1 and V2 are closed.

### Problems found in the spec

**Could change scores: decide before building**

1. **Core operating margin (MET-08) penalizes schools that live on their endowment.** PRE-03 removes all investment return, including the endowment money a school spends on operations, but the expenses that money pays for stay in. The median core margin is −15.5% for schools with $100,000+ endowment per FTE and about +1.3% for schools with no endowment value. This also drives STRUCTURAL_DEFICIT.
2. **Investment return (`F2D10`) does not appear to mean the same thing at every school.** Wittenberg's looks like its annual endowment draw rather than its market return (details in V5). Subtracting it does something different there than at Kenyon.
3. **Schools with no endowment get their biggest weakness ignored.** IPEDS leaves the endowment blank, not $0, when a school says it has none. The spec then drops MET-02 and rescales the weights, so the "$0 → 0" rule never applies to them. This affects 276 schools. Counting them as $0 would lower the typical score by 16 points and change the band for 191.
4. **A zero in expendable net assets (`F2I05`) usually isn't a real zero.** 118 schools report exactly 0 for FY2024, and 117 of those also report non-zero unrestricted net assets. Scored as written, they get 25 on the reserve ratio. Capital's FY2020 value is one of these zeros.
5. **Headcount growth can be part-time growth.** Kenyon's +39% trend scores 100, but its full-time headcount rose only 7.6%. Part-time students went from 8 to 432 between Fall 2022 and Fall 2023. Fall 2020 is also an unusual pandemic-year baseline for every school.
6. **Restricted gifts count as core revenue.** `F2D16` includes donor-restricted money, so a large gift for the endowment or a building looks like operating income. Kenyon's FY2024 total includes $98,965,502 of restricted revenue (some of it investment return).

**Errors or gaps in the spec text**

7. **The closure codes in the back-test section are wrong.** It says C = closed and M = merged. The dictionary says **D = out of business, M = closed in the current year, C = combined with another institution**. As written, the back-test would miss nearly all closures: in HD2024, 17 of 19 closed in-scope schools are coded D.
8. **The pre-FY2020 fallback for expendable net assets is never needed, and isn't equivalent.** The earliest finance file is FY2020. The fallback leaves investment in buildings in the total; on FY2024 data it gives a median reserve ratio of 1.60, against 0.85 from `F2I05`.
9. **The 3-year enrollment fallback has a gap.** A 4-year change needs five falls, but the fallback starts at "fewer than 4", so exactly four falls is undefined. Suggested wording: "fewer than 5".
10. **Enrollment trend can be scored for only one year.** With five falls on hand, earlier years have no MET-04. Five-year composite trends, and back-test scores for closed schools, would leave out a 20% metric.
11. **Fiscal year and fall are not paired.** FY2024 ended in mid-2024, but the latest fall is Fall 2024, after the year closed. I used Fall 2020 to Fall 2024, as the spec's "most recent fall" implies. Using Fall 2023 instead leaves all three V5 scores unchanged.
12. **The worked example fails with Python's default rounding.** `round(62.5)` gives 62, not 63. The build needs round-half-up; 190 FY2024 scores would otherwise be one point off.
13. **The build-plan filter omits `DEGGRANT = 1`,** though the scope table requires degree-granting schools. "Active" also needs a definition; I used `CYACTIVE = 1`.
14. **Some finance records mix one campus with a whole system.** 34 in-scope schools are parent campuses. At 13 of them, `F2E131` covers one campus while `F2I07` and the balance sheet cover the whole system, so the reserve ratio is overstated. Indiana Wesleyan, for example, has `F2E131` of $89.9M and `F2I07` of $182.1M. Endowment per FTE has the same risk. Another 41 schools have no finance row because a parent reports for them.
15. **No-debt schools conflict with the null rule.** The spec says a zero denominator returns null, but also scores no debt as 100. I treated reported debt of 0 as 100 and blank debt as null. Nine schools have no debt *and* negative expendable assets, and still score 100.

### What I need from you

1. **V2:** the audited-statement figures listed in the V2 section, for Kenyon and Wittenberg.
2. **V5:** review the three schools, especially the four oddities listed there.
3. **V1:** approve using the 2024 value of `CARNEGIEIC` for all years (recommended, since it is only displayed), or choose another option.
4. **Formulas:** decide how to handle problems 1–6. Nothing has been changed.

---

## 1. Files found

The data folder has 91 files: 74 CSVs in `Raw Data`, 16 dictionaries in `Documentation`, and a download log. Every CSV opened cleanly, with no malformed rows.

| File | Years found | Needed by spec | Status |
| --- | --- | --- | --- |
| HD (institutional) | 2020–2024 | Yes | Complete |
| F2 (finance, FASB) | FY2020–FY2024 (`f1920` to `f2324`) | Yes | Complete |
| EFIA (12-month activity, FTE) | 2020–2024 | Yes | Complete; no dictionary |
| EF part A (fall enrollment) | Fall 2020–2024 | Yes | Complete |
| EF part D (retention, ratio) | Fall 2020–2024 | Context only | Complete |
| SFA (financial aid) | 2019-20 to 2023-24 | Context only | Complete |
| IC_AY / COST1 (prices) | IC_AY 2020–2023, COST1 2024 | Context only | Complete |
| EFFY, F1A, DRVIC, FLAGS | Various | No | Extra. FLAGS is useful for spotting parent and child campuses. |

**Missing**

- **EFIA dictionary.** Not in the folder. It didn't block V3 (see below), but it's worth downloading.
- **Dictionaries before the latest year.** The folder has one year of each, mostly 2024. Earlier field meanings were tested through the data instead.
- **Finance before FY2020, and a sixth fall.** Not required, but they limit trends (problems 8 and 10).

The FY2024 finance file is labeled a provisional release. The four earlier years are revised (`_rv`) files.

**Schools in scope, 2024:** 1,621 private nonprofit 4-year schools → 1,604 active → 1,599 degree-granting → **1,546 with finance data**. Of the 53 without it, 41 report through a parent campus, 9 did not respond, and 3 are "not applicable".

## 2. Results by check

### V1: Every field exists — Fail (one display-only field)

| Field | 2020 | 2021 | 2022 | 2023 | 2024 |
| --- | --- | --- | --- | --- | --- |
| UNITID, INSTNM, STABBR, CITY, CONTROL, ICLEVEL, ACT, CLOSEDAT | Yes | Yes | Yes | Yes | Yes |
| **CARNEGIEIC** | **No** | **No** | **No** | **No** | Yes |
| F2D16, F2D10, F2E131, F2I07, F2D01, F2C08 | Yes | Yes | Yes | Yes | Yes |
| F2I05, F2I06, F2A03A, F2H01, F2H02, F2D13 | Yes | Yes | Yes | Yes | Yes |
| F2A04, F2A05A, F2A05B (restricted-asset fallback) | Yes | Yes | Yes | Yes | Yes |
| FTEUG, FTEGD, FTEDPP | Yes | Yes | Yes | Yes | Yes |
| EFTOTLT, EFALEVEL | Yes | Yes | Yes | Yes | Yes |

- **`CARNEGIEIC` is the 2025 Carnegie classification,** which is why older files lack it. The older `C18BASIC` and `C21BASIC` use a different scheme, so they can't be mixed with it. The 2024 file covers 1,575 of the 1,659 schools in scope in 2020, and more in later years.
- **Meanings match the spec** in the FY2024 dictionary for every mapped finance field.
- **Meanings hold in earlier years, as far as the data can show.** In all five years, the revenue lines add up exactly to `F2D16` for every school.
- **The expense cross-check mostly holds.** `F2E131` equals `F2I07` at all but 11–14 schools a year where both are filled in. All 13 FY2024 exceptions are multi-campus parents (problem 14).
- **Restricted net assets:** no rename within FY2020–FY2024. The FY2019 change can't be tested, because no earlier files are on hand.
- **Plant debt:** `F2I06` matched `F2A03A` at every school in FY2020, but differs at 194 schools in FY2024 (by more than 10% at 77). The fallback is close, not identical.

### V2: Is F2D01 net or gross? — Needs my input

**The dictionary says net.** From `f2324_f2_dict_finance.xlsx`:

- `F2D01` is tuition and fees "net of any allowances applied in the general purpose financial statements."
- `F2C08` is the allowance applied to tuition; the dictionary says that adding it to tuition revenue gives gross tuition.

**The data agrees.** In FY2024, `F2C08` is larger than `F2D01` at 418 of 1,546 schools. If `F2D01` were gross, those schools would be discounting more than 100% of tuition. At Wittenberg, subtracting again would turn net tuition into −$21,325,274.

So PRE-02 should use `F2D01` as it is, and MET-09's denominator (`F2D01 + F2C08`) is correctly gross tuition.

**Figures to look up.** Use the audited statements for the **fiscal year ended June 30, 2024**. The figures are on the statement of activities, or in the revenue note if the statement shows only a net amount. The school's finance office page is the first place to try; the Federal Audit Clearinghouse (fac.gov) may also have them.

| # | Find this in the audit | Kenyon should show | Wittenberg should show |
| --- | --- | ---: | ---: |
| A | Gross tuition and fees, before aid | 125,468,001 | 54,558,762 |
| B | Scholarships, discounts or aid deducted from tuition | 59,908,950 | 37,942,018 |
| C | **Net tuition and fees** | **65,559,051** | **16,616,744** |
| D | Room, board and other auxiliary revenue | 32,149,991 | 10,557,432 |
| E | Total investment return, operating plus nonoperating | 82,360,072 | 7,898,868 |

How to read the result:

- **Line C matches `F2D01`:** net is confirmed, and V2 passes.
- **Line A matches `F2D01` instead:** it is gross, and PRE-02 must subtract `F2C08`.
- **The audit shows one combined "net student revenue" line** (tuition plus room and board): compare it with C + D, which is 97,709,042 for Kenyon and 27,174,176 for Wittenberg.
- Small differences from rounding or grouping of fees are normal.

Line E isn't part of V2. It would settle problem 2, so it's worth noting while you have the audit open.

### V3: FTE source — Pass

| Field | Meaning | Use |
| --- | --- | --- |
| `FTEUG` | Reported undergraduate FTE | Yes |
| `FTEGD` | Reported graduate FTE, excluding professional-practice students | Yes |
| `FTEDPP` | Reported professional-practice FTE (law, medicine, pharmacy) | Yes |
| `EFTEUG`, `EFTEGD` | IPEDS estimates from credit hours | No; there's no estimate for professional practice |

- **All three must be added.** Leaving out `FTEDPP` would understate 493 schools in 2024, including Capital, where it is 526 of 2,448.
- **Evidence:** the folder has no EFIA dictionary, so meanings come from [published IPEDS table notes](https://rdrr.io/github/Sorenson-Impact/tidyipeds/man/efia.html) and the data. California Western School of Law, for example, has 652 FTE, all of it in `FTEDPP`.
- **Years line up.** EFIA 2024 covers July 2023 to June 2024, matching FY2024 for schools with a June year-end.
- Blank components should count as zero only when at least one of the three is filled in.

### V4: Enrollment total row — Pass

`EFALEVEL = 1` ("All students total") is the code in all five years. Each school has exactly one such row, and nationally it equals undergraduate plus graduate (2 + 12) and full-time plus part-time (21 + 41) every year.

| School | EF2024A total | College Navigator, Fall 2024 | Match |
| --- | ---: | ---: | --- |
| [Kenyon](https://nces.ed.gov/collegenavigator/?id=203535) | 2,249 | 2,249 | Yes |
| [Capital](https://nces.ed.gov/collegenavigator/?id=201548) | 2,263 | 2,263 | Yes |
| [Wittenberg](https://nces.ed.gov/collegenavigator/?id=206525) | 1,285 | 1,285 | Yes |

College Navigator shows only the latest fall, so earlier years were confirmed by the code and totals, not the website.

### V6: Sanity ranges — Needs my input

FY2024, 1,546 schools. The percentage is of schools that have the metric.

| Flag | Schools | Share | Over 10%? | Likely cause |
| --- | ---: | ---: | --- | --- |
| SEVERE_OPERATING_DEFICIT | 615 of 1,545 | 39.8% | **Yes** | Formula (problem 1) |
| STRUCTURAL_DEFICIT | 516 of 1,529 | 33.7% | **Yes** | Formula (problem 1) |
| NO_PLANT_DEBT | 417 of 1,491 | 28.0% | **Yes** | Mostly plausible: 345 have under 1,000 students |
| SEVERE_ENROLLMENT_DECLINE | 235 of 1,521 | 15.5% | **Yes** | Looks real, spread across school sizes |
| HIGH_DISCOUNT_RATE | 191 of 1,541 | 12.4% | **Yes** | Looks real: rose steadily from 8.3% in FY2020 |
| FTE_IMPLAUSIBLY_LOW | 177 of 1,539 | 11.5% | **Yes** | Real: 127 are theological schools, and 174 also had fall headcount under 200 |
| EXTREME_TUITION_DEPENDENCY | 123 of 1,545 | 8.0% | No | |
| VERY_HIGH_ENDOWMENT_PER_FTE | 88 of 1,266 | 7.0% | No | |
| NEGATIVE_VIABILITY_RATIO | 57 of 1,074 | 5.3% | No | |
| NEGATIVE_EXPENDABLE_ASSETS | 66 of 1,491 | 4.4% | No | |
| Hospital revenue note | 32 of 1,544 | 2.1% | No | |
| 3-year trend fallback | 9 of 1,521 | 0.6% | No | Four-fall schools included (problem 9) |
| NEGATIVE_NET_TUITION | 0 of 1,546 | 0.0% | No | Also consistent with F2D01 being net |
| EXPENDABLE_ASSETS_CALCULATED | 0 | 0.0% | No | Never applies (problem 8) |

Score completeness: 1,236 schools have all six metrics, 310 have 3–5 (PARTIAL_SCORE), and none have fewer than 3.

**Is the core margin a mapping error?** No. The fields are correct; the formula causes it. Severe deficits by endowment size:

| Endowment per FTE | Schools | Severe core deficit | Median core margin | Median all-in margin |
| --- | ---: | ---: | ---: | ---: |
| None or not available | 280 | 83 (30%) | 1.3% | 2.3% |
| Under $5,000 | 131 | 42 (32%) | −1.8% | 1.0% |
| $5,000–$19,999 | 285 | 82 (29%) | −4.3% | 1.9% |
| $20,000–$49,999 | 308 | 115 (37%) | −5.6% | 6.5% |
| $50,000–$99,999 | 224 | 102 (46%) | −8.8% | 9.7% |
| $100,000 and over | 318 | 191 (60%) | −15.5% | 21.2% |

**A possible fix, for your decision:** add the endowment spending draw (`F2H03C`, available every year) back into core revenue. That still excludes market swings. Severe deficits would fall from 615 to 336 schools (21.7%). It would not fix problem 2, and the field's sign is inconsistent in FY2020–FY2022, so the absolute value is needed.

Flag rates by year:

| Flag | FY2020 | FY2021 | FY2022 | FY2023 | FY2024 |
| --- | ---: | ---: | ---: | ---: | ---: |
| SEVERE_OPERATING_DEFICIT | 25.5% | 17.5% | 21.2% | 37.8% | 39.8% |
| STRUCTURAL_DEFICIT | – | – | 20.6% | 22.9% | 33.7% |
| NO_PLANT_DEBT | 24.3% | 25.9% | 27.5% | 27.2% | 28.0% |
| HIGH_DISCOUNT_RATE | 8.3% | 9.1% | 10.4% | 11.4% | 12.4% |
| FTE_IMPLAUSIBLY_LOW | 11.5% | 11.2% | 11.2% | 11.4% | 11.5% |
| EXTREME_TUITION_DEPENDENCY | 8.7% | 5.1% | 5.0% | 6.4% | 8.0% |
| VERY_HIGH_ENDOWMENT_PER_FTE | 5.0% | 6.7% | 5.6% | 6.2% | 7.0% |
| NEGATIVE_EXPENDABLE_ASSETS | 3.8% | 2.4% | 4.1% | 4.1% | 4.4% |
| NEGATIVE_VIABILITY_RATIO | 3.6% | 2.0% | 4.1% | 4.5% | 5.3% |

## 3. V5: Three schools side by side — Needs my input

All three are active, private nonprofit, degree-granting 4-year schools with a fiscal year ending June 30, 2024.

### Please look at these four things

1. **Kenyon's enrollment growth.** The +39% trend comes mostly from part-time students, who went from 8 to 432 in Fall 2023. Full-time headcount went from 1,610 to 1,732, and has fallen since Fall 2021. Do you know what the part-time students are? A dual-enrollment program is one possibility.
2. **Capital's expendable net assets look too high.** It reports $174,614,633, but by IPEDS's own definition the figure can't exceed unrestricted plus temporarily restricted net assets, which total $142,266,967. The scores stay at 100 even at that ceiling. Nationally, 145 schools have the same problem. Its FY2020 value is 0, which isn't believable either.
3. **Wittenberg's investment return.** It stays between $7.9M and $10.1M from FY2021 to FY2024, even in FY2022, when its endowment fell by $16.8M. Gains and losses seem to sit in "other changes in net assets" (+$23.8M in FY2021, −$16.8M in FY2022). If so, its −69% core margin removes the draw it runs on, not market gains. Its all-in margin is still −37%.
4. **Wittenberg's expendable net assets collapsed** from $65,976,681 in FY2022 to −$350,014 in FY2023. This may be a change in how it was calculated: subtracting net plant from its other reported figures gives almost the same FY2023 and FY2024 ratios (0.0101 and 0.0082), but not the earlier ones.

**Flags raised, FY2024**

- **Kenyon:** none.
- **Capital:** SEVERE_ENROLLMENT_DECLINE, SEVERE_OPERATING_DEFICIT, STRUCTURAL_DEFICIT. Its core margin was −8.4% in FY2023; federal grants then fell from $10.9M to $0.9M.
- **Wittenberg:** SEVERE_OPERATING_DEFICIT, STRUCTURAL_DEFICIT, HIGH_DISCOUNT_RATE.

### Inputs, FY2024

| Input | Kenyon (203535) | Capital (201548) | Wittenberg (206525) |
| --- | ---: | ---: | ---: |
| F2D01 net tuition and fees | 65,559,051 | 39,778,769 | 16,616,744 |
| F2C08 allowances applied to tuition | 59,908,950 | 50,624,592 | 37,942,018 |
| F2D16 total revenues and investment return | 243,454,854 | 75,316,787 | 41,907,071 |
| F2D10 investment return | 82,360,072 | 14,878,694 | 7,898,868 |
| F2E131 total expenses | 146,504,274 | 79,268,413 | 57,352,587 |
| F2I07 total expenses (cross-check) | 146,504,274 | 79,268,413 | 57,352,587 |
| F2I05 expendable net assets | 394,455,013 | 174,614,633 | 472,074 |
| F2I06 plant-related debt | 260,303,093 | 38,227,073 | 37,696,067 |
| F2A03A plant debt (fallback, not used) | 260,303,093 | 37,792,963 | 37,696,067 |
| F2H01 endowment, start of year | 560,253,833 | 131,105,139 | 102,600,222 |
| F2H02 endowment, end of year | 626,603,453 | 140,653,264 | 96,621,956 |
| F2D13 hospital revenue | 0 | 0 | 0 |
| FTEUG undergraduate FTE | 2,002 | 1,742 | 1,314 |
| FTEGD graduate FTE | not reported | 180 | 29 |
| FTEDPP professional-practice FTE | not reported | 526 | not reported |
| Fall 2020 headcount | 1,615 | 3,020 | 1,488 |
| Fall 2021 headcount | 1,875 | 2,820 | 1,326 |
| Fall 2022 headcount | 1,885 | 2,617 | 1,299 |
| Fall 2023 headcount | 2,184 | 2,388 | 1,333 |
| Fall 2024 headcount | 2,249 | 2,263 | 1,285 |

Every F2 value above carries the IPEDS imputation code R (reported by the school, not estimated). Dollar amounts are whole dollars.

### Calculated values, FY2024

| Value | Formula | Kenyon | Capital | Wittenberg |
| --- | --- | ---: | ---: | ---: |
| PRE-01 FTE | FTEUG + FTEGD + FTEDPP | 2,002 | 2,448 | 1,343 |
| PRE-02 Net tuition | F2D01 | 65,559,051 | 39,778,769 | 16,616,744 |
| PRE-03 Core revenues | F2D16 − F2D10 | 161,094,782 | 60,438,093 | 34,008,203 |
| PRE-04 Expendable net assets | F2I05 | 394,455,013 | 174,614,633 | 472,074 |
| MET-01 Tuition dependence | F2D01 ÷ core revenues | 0.4070 | 0.6582 | 0.4886 |
| MET-02 Endowment per FTE | F2H02 ÷ FTE | 312,988.7378 | 57,456.3987 | 71,944.8667 |
| MET-04 Enrollment trend (4-year) | (Fall 2024 − Fall 2020) ÷ Fall 2020 | 0.3926 | -0.2507 | -0.1364 |
| MET-06 Primary reserve ratio | F2I05 ÷ F2E131 | 2.6924 | 2.2028 | 0.0082 |
| MET-07 Viability ratio | F2I05 ÷ F2I06 | 1.5154 | 4.5678 | 0.0125 |
| MET-08 Core operating margin | (core revenues − F2E131) ÷ core revenues | 0.0906 | -0.3116 | -0.6864 |
| MET-03 Endowment growth | (F2H02 − F2H01) ÷ F2H01 | 0.1184 | 0.0728 | -0.0583 |
| MET-09 Discount rate | F2C08 ÷ (F2D01 + F2C08) | 0.4775 | 0.5600 | 0.6954 |
| All-in margin | (F2D16 − F2E131) ÷ F2D16 | 0.3982 | -0.0525 | -0.3686 |

### Arithmetic written out, FY2024

**Kenyon**

- Core revenues: 243,454,854 − 82,360,072 = 161,094,782
- Tuition dependence: 65,559,051 ÷ 161,094,782 = 0.4070
- Endowment per FTE: 626,603,453 ÷ 2,002 = $312,988.74
- Enrollment trend: (2,249 − 1,615) ÷ 1,615 = 0.3926
- Primary reserve: 394,455,013 ÷ 146,504,274 = 2.6924
- Viability: 394,455,013 ÷ 260,303,093 = 1.5154
- Core margin: (161,094,782 − 146,504,274) ÷ 161,094,782 = 0.0906

**Capital**

- Core revenues: 75,316,787 − 14,878,694 = 60,438,093
- Tuition dependence: 39,778,769 ÷ 60,438,093 = 0.6582
- Endowment per FTE: 140,653,264 ÷ 2,448 = $57,456.40
- Enrollment trend: (2,263 − 3,020) ÷ 3,020 = -0.2507
- Primary reserve: 174,614,633 ÷ 79,268,413 = 2.2028
- Viability: 174,614,633 ÷ 38,227,073 = 4.5678
- Core margin: (60,438,093 − 79,268,413) ÷ 60,438,093 = -0.3116

**Wittenberg**

- Core revenues: 41,907,071 − 7,898,868 = 34,008,203
- Tuition dependence: 16,616,744 ÷ 34,008,203 = 0.4886
- Endowment per FTE: 96,621,956 ÷ 1,343 = $71,944.87
- Enrollment trend: (1,285 − 1,488) ÷ 1,488 = -0.1364
- Primary reserve: 472,074 ÷ 57,352,587 = 0.0082
- Viability: 472,074 ÷ 37,696,067 = 0.0125
- Core margin: (34,008,203 − 57,352,587) ÷ 34,008,203 = -0.6864

### Scores, FY2024

| Metric (weight) | Kenyon | Capital | Wittenberg |
| --- | ---: | ---: | ---: |
| MET-01 Tuition dependence (25%) | 75 | 40 | 75 |
| MET-02 Endowment per FTE (25%) | 100 | 75 | 75 |
| MET-04 Enrollment trend (4-year) (20%) | 100 | 5 | 25 |
| MET-06 Primary reserve ratio (15%) | 100 | 100 | 25 |
| MET-08 Core operating margin (10%) | 100 | 5 | 5 |
| MET-07 Viability ratio (5%) | 100 | 100 | 25 |
| Weighted average | 93.75 | 50.25 | 48.00 |
| **Composite** | **94** | **50** | **48** |
| **Band** | **Strong** | **Below average** | **Below average** |

### Five-year history

Enrollment trend is omitted: five falls exist only for the latest year.

**Kenyon**

| Value | FY2020 | FY2021 | FY2022 | FY2023 | FY2024 |
| --- | ---: | ---: | ---: | ---: | ---: |
| F2D01 net tuition | 63,918,874 | 46,718,040 | 67,284,866 | 66,805,901 | 65,559,051 |
| F2C08 allowances | 40,799,231 | 39,847,911 | 53,095,420 | 57,180,232 | 59,908,950 |
| F2D16 total revenues | 128,276,147 | 238,930,090 | 142,998,838 | 198,672,513 | 243,454,854 |
| F2D10 investment return | 3,145,009 | 143,054,829 | -26,180,646 | 54,022,509 | 82,360,072 |
| Core revenues | 125,131,138 | 95,875,261 | 169,179,484 | 144,650,004 | 161,094,782 |
| F2E131 total expenses | 115,110,669 | 113,097,370 | 131,638,436 | 136,636,782 | 146,504,274 |
| F2I05 expendable net assets | 577,532,033 | 412,626,344 | 357,604,205 | 354,123,853 | 394,455,013 |
| F2I06 plant debt | 268,676,681 | 266,558,305 | 264,390,749 | 262,827,650 | 260,303,093 |
| F2H01 endowment, start | 422,019,041 | 419,099,295 | 545,722,456 | 517,006,638 | 560,253,833 |
| F2H02 endowment, end | 419,099,295 | 545,722,456 | 517,006,638 | 560,253,833 | 626,603,453 |
| FTE | 1,939 | 1,858 | 2,057 | 2,068 | 2,002 |
| MET-01 Tuition dependence | 0.5108 | 0.4873 | 0.3977 | 0.4618 | 0.4070 |
| MET-02 Endowment per FTE | 216,142 | 293,715 | 251,340 | 270,916 | 312,989 |
| MET-06 Primary reserve | 5.0172 | 3.6484 | 2.7166 | 2.5917 | 2.6924 |
| MET-07 Viability | 2.1495 | 1.5480 | 1.3526 | 1.3474 | 1.5154 |
| MET-08 Core margin | 0.0801 | -0.1796 | 0.2219 | 0.0554 | 0.0906 |
| All-in margin | 0.1026 | 0.5267 | 0.0794 | 0.3123 | 0.3982 |
| MET-03 Endowment growth | -0.0069 | 0.3021 | -0.0526 | 0.0836 | 0.1184 |
| MET-09 Discount rate | 0.3896 | 0.4603 | 0.4411 | 0.4612 | 0.4775 |

**Capital**

| Value | FY2020 | FY2021 | FY2022 | FY2023 | FY2024 |
| --- | ---: | ---: | ---: | ---: | ---: |
| F2D01 net tuition | 47,473,143 | 46,490,574 | 43,631,760 | 41,963,381 | 39,778,769 |
| F2C08 allowances | 56,788,874 | 54,525,601 | 53,077,531 | 52,405,913 | 50,624,592 |
| F2D16 total revenues | 74,769,475 | 108,635,251 | 59,640,582 | 81,309,676 | 75,316,787 |
| F2D10 investment return | 1,690,796 | 35,015,439 | -14,246,389 | 9,387,614 | 14,878,694 |
| Core revenues | 73,078,679 | 73,619,812 | 73,886,971 | 71,922,062 | 60,438,093 |
| F2E131 total expenses | 77,558,548 | 73,287,820 | 78,084,252 | 77,961,144 | 79,268,413 |
| F2I05 expendable net assets | 0 | 165,929,829 | 149,424,584 | 169,787,456 | 174,614,633 |
| F2I06 plant debt | 28,623,968 | 26,910,483 | 24,652,261 | 38,352,174 | 38,227,073 |
| F2H01 endowment, start | 106,298,280 | 107,449,057 | 136,926,898 | 125,406,226 | 131,105,139 |
| F2H02 endowment, end | 107,449,057 | 136,926,898 | 125,406,226 | 131,105,139 | 140,653,264 |
| FTE | 3,384 | 2,998 | 2,783 | 2,622 | 2,448 |
| MET-01 Tuition dependence | 0.6496 | 0.6315 | 0.5905 | 0.5835 | 0.6582 |
| MET-02 Endowment per FTE | 31,752 | 45,673 | 45,062 | 50,002 | 57,456 |
| MET-06 Primary reserve | 0.0000 | 2.2641 | 1.9136 | 2.1778 | 2.2028 |
| MET-07 Viability | 0.0000 | 6.1660 | 6.0613 | 4.4271 | 4.5678 |
| MET-08 Core margin | -0.0613 | 0.0045 | -0.0568 | -0.0840 | -0.3116 |
| All-in margin | -0.0373 | 0.3254 | -0.3092 | 0.0412 | -0.0525 |
| MET-03 Endowment growth | 0.0108 | 0.2743 | -0.0841 | 0.0454 | 0.0728 |
| MET-09 Discount rate | 0.5447 | 0.5398 | 0.5488 | 0.5553 | 0.5600 |

**Wittenberg**

| Value | FY2020 | FY2021 | FY2022 | FY2023 | FY2024 |
| --- | ---: | ---: | ---: | ---: | ---: |
| F2D01 net tuition | 20,967,209 | 19,035,631 | 16,988,470 | 15,303,215 | 16,616,744 |
| F2C08 allowances | 37,200,681 | 36,610,311 | 34,493,326 | 36,220,500 | 37,942,018 |
| F2D16 total revenues | 43,949,258 | 54,280,708 | 51,086,110 | 45,866,352 | 41,907,071 |
| F2D10 investment return | 768,818 | 8,289,399 | 10,059,840 | 8,085,350 | 7,898,868 |
| Core revenues | 43,180,440 | 45,991,309 | 41,026,270 | 37,781,002 | 34,008,203 |
| F2E131 total expenses | 53,848,710 | 51,937,348 | 56,786,867 | 59,591,374 | 57,352,587 |
| F2I05 expendable net assets | 59,757,085 | 89,413,889 | 65,976,681 | -350,014 | 472,074 |
| F2I06 plant debt | 69,752,320 | 44,825,765 | 40,343,924 | 39,364,821 | 37,696,067 |
| F2H01 endowment, start | 119,152,389 | 116,489,449 | 125,602,173 | 108,829,152 | 102,600,222 |
| F2H02 endowment, end | 116,489,449 | 125,602,173 | 108,829,152 | 102,600,222 | 96,621,956 |
| FTE | 1,638 | 1,547 | 1,310 | 1,330 | 1,343 |
| MET-01 Tuition dependence | 0.4856 | 0.4139 | 0.4141 | 0.4051 | 0.4886 |
| MET-02 Endowment per FTE | 71,117 | 81,191 | 83,076 | 77,143 | 71,945 |
| MET-06 Primary reserve | 1.1097 | 1.7216 | 1.1618 | -0.0059 | 0.0082 |
| MET-07 Viability | 0.8567 | 1.9947 | 1.6354 | -0.0089 | 0.0125 |
| MET-08 Core margin | -0.2471 | -0.1293 | -0.3842 | -0.5773 | -0.6864 |
| All-in margin | -0.2252 | 0.0432 | -0.1116 | -0.2992 | -0.3686 |
| MET-03 Endowment growth | -0.0223 | 0.0782 | -0.1335 | -0.0572 | -0.0583 |
| MET-09 Discount rate | 0.6395 | 0.6579 | 0.6700 | 0.7030 | 0.6954 |

**Fall headcount by attendance (EF part A, EFALEVEL 21 and 41)**

| School | Fall 2020 | Fall 2021 | Fall 2022 | Fall 2023 | Fall 2024 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Kenyon full-time | 1,610 | 1,868 | 1,877 | 1,752 | 1,732 |
| Kenyon part-time | 5 | 7 | 8 | 432 | 517 |
| Capital full-time | 2,671 | 2,524 | 2,360 | 2,173 | 2,079 |
| Capital part-time | 349 | 296 | 257 | 215 | 184 |
| Wittenberg full-time | 1,409 | 1,252 | 1,227 | 1,270 | 1,226 |
| Wittenberg part-time | 79 | 74 | 72 | 63 | 59 |
