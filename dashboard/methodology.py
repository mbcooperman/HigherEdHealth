"""Methodology page. Weights and thresholds are read from scoring_config.py."""
import pandas as pd
import streamlit as st

import scoring_config as cfg
from dashboard import common as c


def limit_text(value, kind):
    text = {"dollars": f"${abs(value):,.0f}", "percent": f"{abs(value):.0%}", "ratio": f"{abs(value):.2f}"}[kind]
    return f"−{text}" if value < 0 else text


def points_table(m):
    if m["id"] == "MET-01":
        bands = cfg.TUITION_DEPENDENCE_BANDS
        rows = [(f"Under {limit_text(v, m['kind'])}", p) for v, p in bands]
        rows.append((f"{limit_text(bands[-1][0], m['kind'])} or more", cfg.TUITION_DEPENDENCE_FLOOR))
    else:
        rows = [(f"{limit_text(v, m['kind'])} or more", p) for v, p in cfg.HIGHER_IS_BETTER_BANDS[m["id"]]]
        if m["id"] == "MET-02":
            rows += [("Above $0", cfg.ENDOWMENT_ABOVE_ZERO_SCORE), ("$0", cfg.ENDOWMENT_ZERO_SCORE)]
        else:
            rows.append(("Anything lower", cfg.HIGHER_IS_BETTER_FLOOR[m["id"]]))
    if m["id"] == "MET-07":
        rows.append(("No building debt", f"{cfg.NO_DEBT_SCORE} ({cfg.NO_DEBT_NEGATIVE_ASSETS_SCORE} if reserves "
                                         "are negative)"))
    return pd.DataFrame([(v, str(p)) for v, p in rows], columns=["Value", "Points"])


st.title("Methodology")
st.write("HigherEd Health scores the financial health of U.S. private nonprofit 4-year colleges from 0 to 100. Each "
         "school earns 0–100 points on six metrics. The composite score is their weighted average, rounded to a whole "
         "number.")

st.subheader("The six metrics and their weights")
for m in c.METRICS:
    st.markdown(c.plain(f"**{m['label']} ({m['weight']}%).** {m['question']} {m['explain']}"))
with st.expander("How values turn into points"):
    st.write("A school gets the points for the first row it meets.")
    columns = st.columns(3)
    for i, m in enumerate(c.METRICS):
        with columns[i % 3]:
            st.markdown(f"**{m['label']}**")
            st.dataframe(points_table(m), hide_index=True, width="stretch")

st.subheader("Bands")
c.band_key()

st.subheader("Partial scores and schools without a score")
st.write(f"If a metric can't be calculated, the others are reweighted and the score is marked partial. A school needs at "
         f"least {cfg.MIN_METRICS_FOR_SCORE} of the {len(c.METRICS)} metrics to get a score. Every FY2020 and FY2021 "
         "score is partial, because the enrollment data starts in FY2020 and no trend can be calculated yet.")
st.write("Schools with no IPEDS finance data aren't scored. Neither are schools that report expenses for one campus "
         "alongside reserves and debt for a whole multi-campus system, because the two can't be compared fairly.")

st.subheader("Data source")
st.markdown("All figures come from [IPEDS](https://nces.ed.gov/ipeds/), the U.S. Department of Education's annual survey "
            "of colleges, for fiscal years 2020–2024. Only active, degree-granting, private nonprofit 4-year colleges "
            "are included.")
st.info(f"**FY{c.PROVISIONAL_YEAR} finance data is a provisional release.** It may still be revised, so "
        f"FY{c.PROVISIONAL_YEAR} scores could change.", icon=":material/info:")

st.subheader("Back-test against closed colleges")
st.write("To test the scores, we looked at private colleges that closed and scored each one on its latest fiscal year "
         "that ended at least a year before it closed.")
st.markdown("""
- **33 of 51 closed colleges (65%) were rated Below average or At risk,** compared with 20% of colleges that stayed open, scored in the same years.
- **It missed some.** The other 18 closed colleges were rated Adequate or Strong.
- **Most low-rated colleges stayed open.** Of 308 rated Below average or At risk in FY2022, 21 (7%) had closed by the FY2024 file, compared with 1% of those rated higher.
""")
st.write("The sample is small, 23 of the 51 scores are partial, and seven of the closed colleges had the same owner. Without "
         "those seven, the figure is 26 of 44 (59%).")
st.markdown("[Full results and limitations](https://github.com/mbcooperman/HigherEdHealth/blob/main/BACKTEST.md)")

st.subheader("Known limitations")
st.markdown("""
- **Scores jump at each threshold.** Two nearly identical schools can land on either side of a cutoff and get different points. Smoother scoring is on the roadmap.
- **Schools report investment returns differently.** Most appear to report their full gains and losses, but some appear to report only about what they spend from their endowment. For those schools, core revenues and the operating margin can look too high. IPEDS has no field that identifies them.
- **Short enrollment trends can hide long declines.** When 4 years of data aren't available, a 3-year or 2-year change is scored on the same scale.
- **FY2020 and FY2021 don't compare cleanly with later years,** because those scores have no enrollment trend.
- **Comparing a partial score with a full score can show a false change.** A score can move because a metric dropped out, not because the school changed. Baldwin Wallace University falls from 65 in FY2022 to 43 in FY2024, but its FY2024 score is missing two metrics. On the four metrics both years share, it falls only from 46 to 43. Comparing score changes only on the same set of metrics is on the roadmap.
- **The figures are self-reported.** Some apparent reporting errors are adjusted and flagged, but others may remain. Scores are not audited and can't tell you whether a particular school will close.
""")
