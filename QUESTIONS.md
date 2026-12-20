# Tested questions

Three questions answered through the read-only Claude connection on 2026-12-20, with the SQL that was run. Each answer was then checked against the dashboard pages, with no differences in the figures. The questions were also tested live in Claude Code through the highered-health MCP server the same day, with matching results. FY2024 finance data is provisional.

## 1. Which private colleges in Ohio fell from Adequate or Strong in FY2022 to Below average or At risk in FY2024?

```sql
SELECT i.institution_name, i.unitid,
       a.composite_score AS fy2022_score, a.band AS fy2022_band,
       b.composite_score AS fy2024_score, b.band AS fy2024_band,
       a.is_partial + b.is_partial AS partial_scores, ROUND(m.fte_enrollment) AS fte_2024
FROM scores a
JOIN scores b ON b.unitid = a.unitid AND b.fiscal_year = 2024
JOIN institution_year i ON i.unitid = b.unitid AND i.fiscal_year = 2024
JOIN metrics m ON m.unitid = b.unitid AND m.fiscal_year = 2024
WHERE a.fiscal_year = 2022
  AND i.state = 'OH'
  AND a.band IN ('Strong', 'Adequate')
  AND b.band IN ('Below average', 'At risk')
ORDER BY b.weighted_average - a.weighted_average, i.institution_name;
```

**13 of the 56 Ohio schools** that were Adequate or Strong in FY2022. Largest drop first. An asterisk marks a partial score in at least one of the two years.

| School | FY2022 | FY2024 | FTE, FY2024 |
| --- | --- | --- | ---: |
| Cincinnati College of Mortuary Science | 81 Strong | 41 Below average | 127 |
| Hiram College | 65 Adequate | 27 At risk | 812 |
| Marietta College | 74 Adequate | 39 Below average | 1,252 |
| Kettering College* | 59 Adequate | 30 At risk | 1,143 |
| Wittenberg University | 56 Adequate | 34 At risk | 1,343 |
| Baldwin Wallace University* | 65 Adequate | 43 Below average | 3,258 |
| Walsh University | 70 Adequate | 51 Below average | 1,974 |
| Mount Vernon Nazarene University | 66 Adequate | 51 Below average | 1,571 |
| Wilberforce University | 63 Adequate | 47 Below average | 610 |
| Capital University | 69 Adequate | 54 Below average | 2,448 |
| Ohio Christian University | 56 Adequate | 42 Below average | 862 |
| Tri-State Bible College | 61 Adequate | 47 Below average | 9 |
| The Christ College of Nursing and Health Sciences* | 63 Adequate | 50 Below average | 719 |

Baldwin Wallace's drop is mostly a false change. Its FY2024 score is missing two metrics; on the four metrics both years share, it goes from 46 to 43 and is Below average in both.

## 2. Which schools had a core operating margin below zero in FY2022, FY2023 and FY2024, and a primary reserve ratio below 0.10 in FY2024?

```sql
SELECT i.institution_name, i.unitid, i.state, ROUND(m24.fte_enrollment) AS fte_2024,
       m22.met_08_core_operating_margin AS margin_2022,
       m23.met_08_core_operating_margin AS margin_2023,
       m24.met_08_core_operating_margin AS margin_2024,
       m24.met_06_primary_reserve_ratio AS reserve_2024,
       s.composite_score, s.band
FROM metrics m24
JOIN metrics m23 ON m23.unitid = m24.unitid AND m23.fiscal_year = 2023
JOIN metrics m22 ON m22.unitid = m24.unitid AND m22.fiscal_year = 2022
JOIN institution_year i ON i.unitid = m24.unitid AND i.fiscal_year = 2024
JOIN scores s ON s.unitid = m24.unitid AND s.fiscal_year = 2024
WHERE m24.fiscal_year = 2024
  AND m22.system_reporting = 0 AND m23.system_reporting = 0 AND m24.system_reporting = 0
  AND m22.met_08_core_operating_margin < 0
  AND m23.met_08_core_operating_margin < 0
  AND m24.met_08_core_operating_margin < 0
  AND m24.met_06_primary_reserve_ratio < 0.10
ORDER BY m24.met_06_primary_reserve_ratio, i.institution_name;
```

**31 schools**, 18 of them with 500 or more FTE students. Lowest reserve ratio first. Another 40 schools had three years of deficits but no usable reserve figure for FY2024, so they can't be tested and aren't listed.

| School | State | FTE | Margin FY2022 | FY2023 | FY2024 | Reserve ratio | Score and band |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Lyon College | AR | 573 | −19.1% | −111.2% | −165.1% | −1.06 | 34 At risk |
| Johnson & Wales University-Charlotte | NC | 1,108 | −7.2% | −38.0% | −34.0% | −0.84 | 12 At risk |
| Pacific Union College | CA | 756 | −26.9% | −19.9% | −12.8% | −0.77 | 21 At risk |
| Antioch College | OH | 112 | −103.5% | −35.7% | −62.0% | −0.70 | 46 Below average |
| University of Valley Forge | PA | 533 | −12.2% | −14.3% | −11.2% | −0.67 | 27 At risk |
| Beth Hamedrash Shaarei Yosher Institute | NY | 83 | −2.5% | −5.0% | −7.5% | −0.62 | 26 At risk |
| Keystone College | PA | 1,116 | −18.0% | −18.1% | −30.5% | −0.58 | 12 At risk |
| Trinity Law School | CA | 386 | −6.6% | −18.0% | −16.0% | −0.42 | 23 At risk |
| Lourdes University | OH | 704 | −8.0% | −12.4% | −11.3% | −0.36 | 13 At risk |
| Nazarene Bible College | CO | 145 | −16.9% | −28.0% | −57.2% | −0.32 | 13 At risk |
| Rider University | NJ | 3,688 | −16.3% | −18.0% | −9.5% | −0.32 | 16 At risk |
| Bais Medrash Mayan Hatorah | NJ | 53 | −28.1% | −23.6% | −25.9% | −0.17 | 19 At risk |
| Bethany Global University | MN | 182 | −0.8% | −3.1% | −13.2% | −0.10 | 12 At risk |
| Northland College | WI | 461 | −10.8% | −23.2% | −4.6% | −0.04 | 17 At risk |
| Visible Music College | TN | 174 | −9.8% | −24.4% | −34.1% | −0.03 | 8 At risk |
| Lane College | TN | 835 | −4.1% | −11.6% | −4.7% | 0.00 | 17 At risk |
| Wittenberg University | OH | 1,343 | −17.8% | −14.8% | −13.9% | 0.01 | 34 At risk |
| Universidad Central de Bayamon | PR | 627 | −1.8% | −20.0% | −26.1% | 0.01 | 16 At risk |
| Remington College-Online Dallas | TX | 114 | −3.4% | −28.9% | −62.9% | 0.03 | 20 At risk |
| Marietta College | OH | 1,252 | −0.7% | −3.2% | −15.8% | 0.03 | 39 Below average |
| Manhattan Christian College | KS | 139 | −1.0% | −5.6% | −27.9% | 0.04 | 35 Below average |
| Webber International University | FL | 838 | −2.9% | −6.3% | −2.6% | 0.05 | 49 Below average |
| Southern College of Optometry | TN | 548 | −3.3% | −0.6% | −2.1% | 0.06 | 59 Adequate |
| Pennsylvania College of Art and Design | PA | 310 | −8.3% | −10.8% | −5.9% | 0.06 | 42 Below average |
| Eureka College | IL | 499 | −3.0% | −8.8% | −15.3% | 0.06 | 44 Below average |
| Carolina University | NC | 663 | −22.4% | −15.6% | −21.7% | 0.07 | 27 At risk |
| Wheeling University | WV | 782 | −5.7% | −1.0% | −30.5% | 0.07 | 49 Below average |
| Washington Adventist University | MD | 564 | −52.9% | −15.3% | −1.4% | 0.07 | 31 At risk |
| Harrisburg University of Science and Technology | PA | 3,021 | −2.4% | −13.8% | −27.7% | 0.07 | 18 At risk |
| Chatham University | PA | 2,163 | −8.7% | −1.1% | −3.2% | 0.09 | 35 Below average |
| Maine Media College | ME | 24 | −0.5% | −1.7% | −14.0% | 0.09 | 42 Below average |

Remington College-Online Dallas was named Remington College-Knoxville in FY2022. The query matches schools by unitid, so the new name doesn't affect it.

## 3. Compare Kenyon, Capital and Wittenberg on tuition dependence and discount rate from FY2020 to FY2024

```sql
SELECT i.institution_name, m.fiscal_year,
       m.met_01_tuition_dependence AS tuition_dependence,
       m.met_09_tuition_discount_rate AS discount_rate
FROM metrics m
JOIN institution_year i USING (unitid, fiscal_year)
WHERE m.unitid IN (203535, 201548, 206525) AND m.system_reporting = 0
ORDER BY i.institution_name, m.fiscal_year;
```

**Tuition dependence (lower is better)**

| School | FY2020 | FY2021 | FY2022 | FY2023 | FY2024 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Kenyon College | 43.0% | 38.9% | 34.6% | 39.4% | 35.1% |
| Capital University | 61.0% | 59.3% | 55.5% | 54.5% | 60.6% |
| Wittenberg University | 43.1% | 29.7% | 35.2% | 29.5% | 33.0% |

**Tuition discount rate**

| School | FY2020 | FY2021 | FY2022 | FY2023 | FY2024 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Kenyon College | 39.0% | 46.0% | 44.1% | 46.1% | 47.8% |
| Capital University | 54.5% | 54.0% | 54.9% | 55.5% | 56.0% |
| Wittenberg University | 63.9% | 65.8% | 67.0% | 70.3% | 69.5% |
