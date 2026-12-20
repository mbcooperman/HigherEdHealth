# Back-test against closed colleges

**33 of the 51 private colleges that closed (65%) were rated Below average or At risk a year or more before closing, versus 20% of schools that stayed open, scored in the same fiscal years.**

Run on 2026-12-20 with `python backtest.py`. No formula, threshold or weight was changed for this test.

## Result

| Band | Closed schools | Share of closed | Share of open schools |
| --- | ---: | ---: | ---: |
| Strong | 5 | 9.8% | 44.8% |
| Adequate | 13 | 25.5% | 34.8% |
| Below average | 15 | 29.4% | 15.0% |
| At risk | 18 | 35.3% | 5.4% |
| **Below average or At risk** | **33** | **64.7%** | **20.4%** |

- **The gap is too large to be chance.** If closing had nothing to do with the band, a gap this size would come up far less than once in a million tries. With only 51 schools, though, the true share of closed schools in the low bands could plausibly be anywhere from 51% to 76%.
- **The scores still missed about a third.** 18 of the 51 were rated Adequate or Strong, and five of those were Strong.
- **A low rating usually does not lead to closure.** Leaving merged schools aside, of the 308 schools rated Below average or At risk in FY2022, 21 (6.8%) had closed by the FY2024 directory file. Of the 1,253 rated Adequate or Strong, 12 (1.0%) had. So a low rating went with a much higher closure rate, but most low-rated schools stayed open.

### By fiscal year

| Fiscal year scored | Closed schools | Low bands | Open schools | Low bands |
| --- | ---: | ---: | ---: | ---: |
| FY2020 | 14 | 12 (86%) | 1,498 | 352 (23%) |
| FY2021 | 8 | 2 (25%) | 1,511 | 193 (13%) |
| FY2022 | 22 | 12 (55%) | 1,528 | 287 (19%) |
| FY2023 | 7 | 7 (100%) | 1,532 | 431 (28%) |

FY2021 is the weak year: only 2 of 8 closed schools were in the low bands. Scores were high across the board that year, with just 13% of open schools in the low bands.

### Does it hold up?

| Check | Closed schools in low bands | Open schools in low bands |
| --- | ---: | ---: |
| All schools | 33 of 51 (65%) | 20% |
| Without the seven-college chain described below | 26 of 44 (59%) | 20% |
| Full scores only, on both sides | 18 of 28 (64%) | 17% |
| 500 or more FTE students | 14 of 18 (78%) | 15% |
| Under 500 FTE students | 19 of 33 (58%) | 30% |

The gap is there every time. It is widest at larger schools and narrowest at very small ones.

## How it was done

1. **Finding closed schools.** Each year's IPEDS directory (HD) file was searched, FY2020 to FY2024, because closed schools drop out of later files. D = out of business and M = closed in the current year count as closed. The school had to be a private nonprofit, 4-year, degree-granting school in the file that coded it closed.
2. **Choosing the year to score.** Each school uses its latest fiscal year with finance data that ended at least one year before its closure date (CLOSEDAT). The year end is the one the school reported to IPEDS, not an assumed June 30. The scores used are 12 to 24 months old at closure.
3. **The comparison group.** Schools that were active in the FY2024 file and never coded closed or merged. Open schools are weighted to match the closed schools' mix of fiscal years.
4. **Checking.** The list of closed schools, years and scores was recalculated separately from the original CSV files, and all 51 matched.

## Limitations

- **Small sample.** There are 51 closed schools, and 33 of them had fewer than 500 FTE students.
- **They are not 51 independent cases.** Seven belonged to one owner, the Center for Excellence in Higher Education, which closed all its colleges on August 1, 2021. All seven were in the low bands. Some others were branch campuses whose parent school is still open, such as Trinity International University-Florida.
- **Many scores are partial.** 23 of the 51 are, including all 22 from FY2020 and FY2021, which have no enrollment trend. Open schools have the same gap in those two years, so the comparison is still like for like.
- **This is hindsight.** IPEDS publishes finance data well after a fiscal year ends, so many of these scores could not have been calculated a full year before the school closed.
- **18 closures could not be tested.** Most had no finance data from a year or more before closing, mainly because they closed in 2020 or early 2021. Three were for-profit by the time they closed, so they were out of scope. They are listed below.
- **Some exits are unexplained.** Another 38 schools left the directory files without a closure code. They are in neither group, and some may have closed or merged.
- **"Stayed open" means open in the FY2024 file.** Some of those schools may have closed since, or may close later.
- **Provisional FY2024 data.** FY2024 finance data is provisional, but no FY2024 score is used here. The latest scores are from FY2023. The FY2024 directory file does decide which schools count as closed or open, so corrections to it could move a school between groups.

## Every closed school

| School | State | Code | Closed | Year scored | Months before | FTE | Score | Band | Partial |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- |
| Christ the King Seminary | NY | D | 2021-06-01 | FY2020 | 12 | 30 | 52 | Below average | Yes |
| Judson College | AL | D | 2021-07-31 | FY2020 | 14 | 227 | 63 | Adequate | Yes |
| California College San Diego | CA | D | 2021-08-01 | FY2020 | 19 | 291 | 12 | At risk | Yes |
| California College San Diego | CA | D | 2021-08-01 | FY2020 | 19 | 544 | 3 | At risk | Yes |
| California College San Diego-CollegeAmerica-Phoenix | AZ | D | 2021-08-01 | FY2020 | 19 | 407 | 46 | Below average | Yes |
| Independence University | UT | D | 2021-08-01 | FY2020 | 19 | 17,129 | 46 | Below average | Yes |
| Stevens-Henager College | UT | D | 2021-08-01 | FY2020 | 19 | 213 | 3 | At risk | Yes |
| Stevens-Henager College | UT | D | 2021-08-01 | FY2020 | 19 | 272 | 3 | At risk | Yes |
| Stevens-Henager College | ID | D | 2021-08-01 | FY2020 | 19 | 211 | 3 | At risk | Yes |
| Becker College | MA | D | 2021-08-31 | FY2020 | 14 | 1,464 | 23 | At risk | Yes |
| Concordia College | NY | D | 2021-08-31 | FY2020 | 14 | 1,924 | 39 | Below average | Yes |
| Ohio Valley University | WV | M | 2021-12-17 | FY2020 | 18 | 274 | 15 | At risk | Yes |
| Pine Manor College | MA | D | 2022-05-11 | FY2020 | 22 | 360 | 31 | At risk | Yes |
| American Conservatory Theater | CA | D | 2022-05-27 | FY2020 | 23 | 80 | 94 | Strong | Yes |
| Birthingway College of Midwifery | OR | D | 2022-06-30 | FY2021 | 18 | 1 | 25 | At risk | Yes |
| Evangelical Theological Seminary | PA | D | 2022-06-30 | FY2021 | 12 | 49 | 88 | Strong | Yes |
| Sierra Nevada University | NV | M | 2022-06-30 | FY2021 | 12 | 540 | 83 | Strong | Yes |
| San Francisco Art Institute | CA | D | 2022-07-15 | FY2021 | 12 | 40 | 72 | Adequate | Yes |
| Alderson Broaddus University | WV | D | 2023-05-03 | FY2021 | 22 | 860 | 73 | Adequate | Yes |
| Finlandia University | MI | D | 2023-05-07 | FY2021 | 22 | 376 | 70 | Adequate | Yes |
| Holy Names University | CA | D | 2023-05-15 | FY2021 | 22 | 877 | 25 | At risk | Yes |
| Iowa Wesleyan University | IA | D | 2023-05-31 | FY2022 | 12 | 762 | 40 | Below average | No |
| California Christian College | CA | D | 2023-06-25 | FY2021 | 24 | 8 | 80 | Strong | Yes |
| Cazenovia College | NY | D | 2023-06-30 | FY2022 | 12 | 699 | 55 | Adequate | No |
| Houston Graduate School of Theology | TX | M | 2023-06-30 | FY2022 | 12 | 89 | 56 | Adequate | No |
| Wright Graduate University for the Realization of Human Potential | WI | D | 2023-07-19 | FY2022 | 19 | 22 | 85 | Strong | No |
| Compass College of Film and Media | MI | D | 2023-08-04 | FY2022 | 13 | 70 | 50 | Below average | No |
| Presentation College | SD | D | 2023-08-04 | FY2022 | 13 | 490 | 69 | Adequate | No |
| Cardinal Stritch University | WI | D | 2023-08-20 | FY2022 | 13 | 1,127 | 51 | Below average | No |
| Alliance University | NY | D | 2023-08-25 | FY2022 | 14 | 1,425 | 19 | At risk | No |
| Medaille University | NY | D | 2023-08-31 | FY2022 | 14 | 2,137 | 46 | Below average | No |
| Rensselaer at Hartford | CT | D | 2023-12-22 | FY2022 | 18 | 50 | 68 | Adequate | No |
| American University of Puerto Rico | PR | D | 2023-12-31 | FY2022 | 18 | 253 | 66 | Adequate | No |
| Oak Point University | IL | M | 2024-04-19 | FY2022 | 22 | 544 | 15 | At risk | Yes |
| University of Saint Katherine | CA | D | 2024-04-25 | FY2022 | 22 | 245 | 58 | Adequate | No |
| Multnomah University | OR | D | 2024-05-01 | FY2022 | 22 | 442 | 56 | Adequate | No |
| Notre Dame College | OH | D | 2024-05-02 | FY2022 | 22 | 1,248 | 51 | Below average | No |
| Wells College | NY | D | 2024-05-10 | FY2022 | 22 | 318 | 55 | Adequate | No |
| Cabrini University | PA | D | 2024-05-11 | FY2022 | 22 | 1,767 | 55 | Adequate | No |
| Lincoln Christian University | IL | D | 2024-05-31 | FY2023 | 12 | 162 | 52 | Below average | No |
| Magdalen College | NH | D | 2024-05-31 | FY2022 | 23 | 66 | 52 | Below average | No |
| Trinity International University-Florida | FL | D | 2024-06-03 | FY2023 | 13 | 88 | 4 | At risk | No |
| Pittsburgh Technical College | PA | D | 2024-06-07 | FY2022 | 23 | 1,723 | 41 | Below average | No |
| University of the Arts | PA | D | 2024-06-07 | FY2022 | 23 | 1,545 | 45 | Below average | No |
| New York Theological Seminary | NY | M | 2024-06-12 | FY2022 | 23 | 95 | 13 | At risk | No |
| Johnson University Florida | FL | D | 2024-06-30 | FY2023 | 12 | 134 | 16 | At risk | No |
| Birmingham-Southern College | AL | D | 2024-07-31 | FY2023 | 14 | 1,019 | 27 | At risk | No |
| Goddard College | VT | D | 2024-08-02 | FY2023 | 13 | 395 | 24 | At risk | No |
| Clarks Summit University | PA | D | 2024-08-09 | FY2023 | 14 | 436 | 31 | At risk | No |
| Hodges University | FL | D | 2024-08-25 | FY2023 | 14 | 410 | 43 | Below average | No |
| Oregon College of Oriental Medicine | OR | M | 2024-08-31 | FY2022 | 23 | 239 | 43 | Below average | No |

## Merged schools

Schools coded C, combined with another institution, are kept separate because some mergers are strategic rather than a sign of distress. **Only 6 could be scored, and 1 of them was in the low bands.** That is too few to draw any conclusion.

| School | State | Code | Date | Year scored | Months before | FTE | Score | Band | Partial |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- |
| Averett University-Non-Traditional Programs | VA | C | Not given | FY2020 | – | 371 | 34 | At risk | Yes |
| Wesley College | DE | C | 2022-01-01 | FY2020 | 18 | 1,166 | 72 | Adequate | Yes |
| Austin Graduate School of Theology | TX | C | Not given | FY2021 | – | 8 | 100 | Strong | Yes |
| Mills College at Northeastern University | CA | C | Not given | FY2021 | – | 852 | 76 | Strong | Yes |
| University of the Sciences | PA | C | Not given | FY2021 | – | 2,326 | 68 | Adequate | Yes |
| Pathways College-Arizona | AZ | C | Not given | FY2022 | – | 0 | 100 | Strong | Yes |

IPEDS gives no date for merged schools. Where none is given, the score is the latest fiscal year that ended at least a year before July 1 of the first file that coded the school as merged, so the one-year gap is approximate. Wesley College was first coded closed, with a date, and later coded merged. Two of these schools, Austin Graduate School of Theology and Pathways College-Arizona, had almost no students, so their scores of 100 mean little.

## Schools that could not be scored

18 closed and 10 merged schools:

| School | State | Code | Date | Why it has no score |
| --- | --- | --- | --- | --- |
| Bethel Seminary-San Diego | CA | M | 2019-06-30 | No finance data from a fiscal year that ended a year or more before |
| Watkins College of Art Design & Film | TN | D | 2020-06-30 | No finance data in any year on hand |
| MacMurray College | IL | D | 2020-07-01 | No finance data in any year on hand |
| Concordia University-Portland | OR | D | 2020-07-11 | No finance data in any year on hand |
| Holy Family College | WI | D | 2020-08-29 | No finance data in any year on hand |
| CollegeAmerica-Colorado Springs | CO | D | 2020-09-13 | No finance data in any year on hand |
| CollegeAmerica-Fort Collins | CO | D | 2020-09-13 | No finance data in any year on hand |
| Stevens-Henager College | UT | M | 2020-09-13 | No finance data in any year on hand |
| Stevens-Henager College | UT | M | 2020-09-13 | No finance data in any year on hand |
| Stevens-Henager College | ID | M | 2020-09-13 | No finance data from a fiscal year that ended a year or more before |
| Southwest University of Visual Arts-Tucson | AZ | D | 2020-11-30 | No finance data in any year on hand |
| John F. Kennedy University | CA | M | 2020-12-31 | No finance data in any year on hand |
| Remington College-Heathrow Campus | FL | M | 2021-01-29 | No finance data from a fiscal year that ended a year or more before |
| Johnson & Wales University-North Miami | FL | D | 2021-05-04 | No finance data from a fiscal year that ended a year or more before |
| Johnson & Wales University-Denver | CO | D | 2021-05-08 | No finance data from a fiscal year that ended a year or more before |
| City College-Miami | FL | D | 2023-04-01 | Not a private nonprofit 4-year school when it closed |
| City College-Gainesville | FL | M | 2023-08-15 | Not a private nonprofit 4-year school when it closed |
| American Academy of Art College | IL | D | 2024-04-19 | Not a private nonprofit 4-year school when it closed |
| Michigan State University-College of Law | MI | C | Not given | No finance data in any year on hand |
| Robert Morris University Illinois | IL | C | Not given | No finance data in any year on hand |
| Saint Luke's College of Health Sciences | MO | C | Not given | No finance data in any year on hand |
| St. Joseph's College-Long Island | NY | C | Not given | No finance data in any year on hand |
| The John Marshall Law School | IL | C | Not given | No finance data in any year on hand |
| University of Redlands Graduate School of Theology | CA | C | Not given | No finance data in any year on hand |
| Antioch University Online | OH | C | Not given | No finance data in any year on hand |
| Antioch University-PhD Program in Leadership and Change | OH | C | Not given | No finance data in any year on hand |
| Linfield University-Online and Continuing Education | OR | C | Not given | No finance data in any year on hand |
| Linfield University-School of Nursing | OR | C | Not given | No finance data in any year on hand |
