"""Rankings page: every scored school for one year."""
import streamlit as st

import scoring_config as cfg
from dashboard import common as c

st.title("Rankings")
first, second, third, fourth, fifth = st.columns([1, 1.4, 1.8, 1.6, 1.2])
year = first.selectbox("Fiscal year", c.years(), format_func=lambda y: f"FY{y}", key="rank_year")
values = ", ".join(f"m.{m['value']}, s.{m['score']}" for m in c.METRICS)
data = c.query(f"""SELECT i.unitid, i.institution_name, i.state, s.band, s.composite_score, s.weighted_average,
                          s.is_partial, m.fte_enrollment, i.plant_related_debt, {values}
                   FROM scores s JOIN metrics m USING (unitid, fiscal_year)
                   JOIN institution_year i USING (unitid, fiscal_year)
                   WHERE fiscal_year = ? AND s.composite_score IS NOT NULL""", (year,))
total = len(data)
metrics = [m for m in c.METRICS if data[m["value"]].notna().any()]

states = second.multiselect("State", sorted(data.state.unique()), placeholder="All states")
bands = third.multiselect("Band", c.BANDS, placeholder="All bands")
by_label = {m["label"]: m for m in metrics}
sort = fourth.selectbox("Sort by", ["Composite score", *by_label])
order = fifth.selectbox("Order", ["Best first", "Worst first"])
large_only = st.toggle(f"Only schools with {c.DEFAULT_MIN_FTE} or more FTE students", value=True, key="large_only",
                       help="Very small schools, such as seminaries, can have extreme figures.")

if large_only:
    data = data[data.fte_enrollment >= c.DEFAULT_MIN_FTE]
if states:
    data = data[data.state.isin(states)]
if bands:
    data = data[data.band.isin(bands)]
worst_first = order == "Worst first"
if sort == "Composite score":
    # The unrounded average has the same order as the composite, and breaks most of its ties.
    keys, ascending = ["weighted_average"], [worst_first]
else:
    metric = by_label[sort]
    lower_is_better = metric["better"] == "Lower"
    keys, ascending = [metric["score"], metric["value"]], [worst_first, worst_first != lower_is_better]
data = data.sort_values([*keys, "institution_name"], ascending=[*ascending, True],
                        na_position="last").reset_index(drop=True)

if year in cfg.PARTIAL_YEARS:
    st.info(f"**All FY{year} scores are partial.** The enrollment data starts in FY2020, so there is no enrollment "
            "trend for FY2020 or FY2021. Don't compare these scores directly with later years.",
            icon=":material/info:")
st.write(f"{len(data):,} of {total:,} scored schools in FY{year}. Select a row to open that school.")
if data.empty:
    st.warning("No schools match these filters.")
    st.stop()

viability = next(m["value"] for m in c.METRICS if m["id"] == "MET-07")
no_debt = data.index[data.plant_related_debt == 0]
table = data.rename(columns={"institution_name": "School", "state": "State", "band": "Band",
                             "composite_score": "Score", **{m["value"]: m["label"] for m in metrics}})
table["Score type"] = ["Partial" if p else "Full" for p in table.is_partial]
formats = {m["label"]: (lambda v, kind=m["kind"]: c.show(v, kind)) for m in metrics}
shown = sorted(formats, key=lambda label: label != sort)  # the sorted metric comes first
styled = (table[["School", "State", "Score", "Band", "Score type", *shown]].style
          .map(lambda band: f"background-color:{c.tint(c.BAND_COLORS[band], 0.28)}", subset=["Band"])
          .format(formats, na_rep="–")
          .format("No debt", subset=(no_debt, [c.METRIC_LABELS[viability]])))
# The key changes with the filters, so a selection can't carry over to another school.
event = st.dataframe(styled, hide_index=True, width="stretch", height=620, on_select="rerun",
                     selection_mode="single-row", key=f"table_{year}_{states}_{bands}_{sort}_{order}_{large_only}",
                     column_config={"School": st.column_config.TextColumn(width=300, pinned=True)})
if event.selection.rows:
    st.session_state["open_school"] = int(data.unitid[event.selection.rows[0]])
    st.session_state["open_year"] = int(year)
    st.switch_page("dashboard/school.py")

c.band_key()
st.caption("Composite scores are ordered by their unrounded average; schools that still tie are listed by name. "
           "Metrics are ordered by their score, then by their value. Use Sort by rather than the column headings, "
           "which sort by value alone.")
st.caption(f"Partial scores leave out at least one metric. A dash means the value isn't available. Ratios above "
           f"{c.RATIO_DISPLAY_CAP} are shown as {c.RATIO_DISPLAY_CAP}+. Schools without a score aren't listed, but "
           "you can look them up on the School page.")
c.provisional_note(year)
