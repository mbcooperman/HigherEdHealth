"""School page: profile, score, the six metrics, flags and trends."""
import altair as alt
import pandas as pd
import streamlit as st

from dashboard import common as c

LINE = "#666666"
BAND_SCALE = alt.Scale(domain=list(c.BAND_COLORS), range=list(c.BAND_COLORS.values()))


def year_axis(labels):
    return alt.X("Year:N", sort=None, scale=alt.Scale(domain=labels), axis=alt.Axis(title=None, labelAngle=0, labelFlush=False))


def composite_chart(history):
    data = pd.DataFrame({
        "Year": "FY" + history.fiscal_year.astype(str),
        "Score": history.composite_score.astype(float),
        "Band": history.band,
        "Type": ["Partial" if p else "Full" for p in history.is_partial],
    })
    x = year_axis(data.Year.tolist())
    y = alt.Y("Score:Q", scale=alt.Scale(domain=[0, 110], nice=False),
              axis=alt.Axis(title=None, values=[0, 25, 50, 75, 100]))
    # Solid between full scores, dashed where either end is partial.
    rows = data.to_dict("records")
    segments = {False: [], True: []}
    for a, b in zip(rows, rows[1:]):
        if not (c.missing(a["Score"]) or c.missing(b["Score"])):
            segments["Partial" in (a["Type"], b["Type"])].append(
                {"Year": a["Year"], "Score": a["Score"], "Year2": b["Year"], "Score2": b["Score"]})
    layers = [alt.Chart(pd.DataFrame(found)).mark_rule(
                  strokeWidth=2, color=LINE, strokeDash=[5, 4] if partial else [1, 0])
              .encode(x=x, y=y, x2="Year2:N", y2="Score2:Q")
              for partial, found in segments.items() if found]
    base = alt.Chart(data.dropna(subset=["Score"])).encode(
        x=x, y=y, tooltip=["Year", alt.Tooltip("Score:Q", format=".0f"), "Band",
                           alt.Tooltip("Type:N", title="Score type")])
    layers += [
        base.transform_filter("datum.Type == 'Full'").mark_point(size=190, filled=True, opacity=1)
            .encode(color=alt.Color("Band:N", scale=BAND_SCALE, legend=None)),
        base.transform_filter("datum.Type == 'Partial'")
            .mark_point(size=170, fill="white", opacity=1, strokeWidth=3)
            .encode(stroke=alt.Stroke("Band:N", scale=BAND_SCALE, legend=None)),
        base.mark_text(dy=-18, fontSize=13, fontWeight=600).encode(text=alt.Text("Score:Q", format=".0f")),
    ]
    return alt.layer(*layers).properties(height=280)


def metric_chart(history, metric):
    values = history[metric["value"]].astype(float).where(history.score_status != "SYSTEM_REPORTING")
    if values.notna().sum() == 0:
        return None
    shown = [c.show(v, metric["kind"]) for v in values]
    if metric["kind"] == "ratio":
        values = values.clip(upper=c.RATIO_DISPLAY_CAP)
    data = pd.DataFrame({"Year": "FY" + history.fiscal_year.astype(str), "Value": values, "Shown": shown})
    axis_format = {"percent": ".0%" if values.max() - values.min() > 0.04 else ".1%",
                   "dollars": "$.2~s", "ratio": ",.2~f"}[metric["kind"]]
    # Always include zero, with headroom for the label but no empty space past zero.
    low, high = min(values.min(), 0), max(values.max(), 0)
    room = (high - low) * 0.15 or 1
    domain = [low - room if low < 0 else 0, high + room]
    base = alt.Chart(data).encode(
        x=year_axis(data.Year.tolist()),
        y=alt.Y("Value:Q", axis=alt.Axis(title=None, format=axis_format, tickCount=4),
                scale=alt.Scale(domain=domain, nice=False)),
        tooltip=["Year", alt.Tooltip("Shown:N", title=metric["label"])])
    known = values.dropna()
    last = data.Year[known.index[-1]]
    # Label under the point after a drop, so it clears the line, if there is room above the axis.
    falling = len(known) > 1 and known.iloc[-1] < known.iloc[-2]
    roomy = known.iloc[-1] - domain[0] > 0.25 * (domain[1] - domain[0])
    return alt.layer(
        base.mark_line(strokeWidth=2, color=LINE),
        base.mark_point(size=70, filled=True, color=LINE, opacity=1),
        base.transform_filter(f"datum.Year == '{last}'").mark_text(dy=15 if falling and roomy else -13, fontWeight=600).encode(text="Shown:N"),
    ).properties(height=190)


def choose_school():
    schools = c.school_list()
    names = {r.unitid: f"{r.institution_name} ({r.city}, {r.state})" for r in schools.itertuples()}
    # A school picked on the rankings page arrives in session state.
    picked = st.session_state.pop("open_school", None)
    if picked in names:
        st.session_state["school"] = picked
        st.session_state["year"] = st.session_state.pop("open_year", None)
    left, right = st.columns([4, 1])
    unitid = left.selectbox("School", list(names), format_func=names.get, index=None, key="school",
                            placeholder="Type a school name")
    if unitid is None:
        st.title("HigherEd Health")
        st.write(f"Financial health scores for U.S. private nonprofit 4-year colleges. Search {len(names):,} "
                 "schools by name above, or browse the Rankings page.")
        st.stop()
    history = c.school_history(unitid)
    available = history.fiscal_year.tolist()[::-1]
    if st.session_state.get("year") not in available:
        st.session_state["year"] = available[0]
    year = right.selectbox("Fiscal year", available, format_func=lambda y: f"FY{y}", key="year")
    return history, history[history.fiscal_year == year].iloc[0]


def header(history, row):
    st.title(row.institution_name)
    where = f"{row.city}, {row.state} · Private nonprofit, 4-year · FY{row.fiscal_year}"
    if not c.missing(row.closed_date):
        where += f" · **Closed {row.closed_date}**"
    st.markdown(where)
    last = history.fiscal_year.max()
    if last < max(c.years()):
        st.caption(f"FY{last} is the last year this school appears in the data. It may have closed, merged or "
                   "changed type since.")


def facts(row):
    fte, endowment = st.columns(2)
    fte.metric("Students (FTE)", c.show(row.fte_enrollment, "count"),
               help="Full-time equivalent students over 12 months. Two half-time students count as about one.")
    endowment.metric("Endowment", "None" if row.has_endowment == "2" else c.money(row.endowment_eoy_used),
                     help="Value at the end of the fiscal year.")


def score_card(row):
    note = '<div style="margin-top:.5rem;font-weight:600">Partial score</div>' if row.is_partial else ""
    st.markdown(
        f'<div style="border:3px {"dashed" if row.is_partial else "solid"} {c.BAND_COLORS[row.band]};'
        f'border-radius:12px;padding:1rem;margin-bottom:1rem;text-align:center"><div style="font-size:.9rem">Composite score</div>'
        f'<div style="font-size:3.5rem;font-weight:700;line-height:1.15">{row.composite_score:.0f}</div>'
        f'{c.band_badge(row.band, large=True)}{note}</div>', unsafe_allow_html=True)


def metrics_table(row):
    def value(m):
        if m["id"] == "MET-07" and row.plant_related_debt == 0:
            return "No debt"
        return c.show(row[m["value"]], m["kind"])
    st.subheader(f"The six metrics, FY{row.fiscal_year}")
    st.dataframe(pd.DataFrame({
        "Metric": [m["label"] for m in c.METRICS],
        "What it asks": [m["question"] for m in c.METRICS],
        "Value": [value(m) for m in c.METRICS],
        "Score": [None if c.missing(row[m["score"]]) else int(row[m["score"]]) for m in c.METRICS],
        "Weight": [f"{m['weight']}%" for m in c.METRICS],
    }), hide_index=True, width="stretch", column_config={
        "What it asks": st.column_config.TextColumn(width=350),
        "Weight": st.column_config.TextColumn(width=60),
        "Score": st.column_config.ProgressColumn("Score (0–100)", min_value=0, max_value=100, format="%d", width=135)})


def context_metrics(row):
    st.markdown("**For context, not scored**")
    for column, m in zip(st.columns(len(c.CONTEXT_METRICS)), c.CONTEXT_METRICS):
        column.metric(m["label"], c.show(row[m["value"]], m["kind"]), help=m["explain"])


def flag_list(row):
    found = c.school_flags(row.unitid, row.fiscal_year)
    noted = found.flag.isin(c.STATUS_FLAGS).any()
    found = [(*c.FLAG_TEXT[f], d) for f, d in zip(found.flag, found.detail) if f not in c.STATUS_FLAGS]
    st.subheader(f"Flags, FY{row.fiscal_year}")
    if not found:
        st.write("No other flags for this year." if noted else "No flags for this year.")
    for group, heading in ((True, "Warning signs"), (False, "Context and data notes")):
        lines = [f"- **{title}.** {text} *({c.flag_detail(detail)})*"
                 for warning, title, text, detail in found if warning == group]
        if lines:
            st.markdown(c.plain(f"**{heading}**\n\n" + "\n".join(lines)))


def trends(history):
    st.subheader("Five-year trends")
    st.markdown("**Composite score**")
    st.altair_chart(composite_chart(history), width="stretch")
    c.band_key()
    if history.is_partial.any():
        st.caption("Hollow points and dashed lines are partial scores, which leave out at least one metric. FY2020 "
                   "and FY2021 are always partial, because the enrollment data starts in FY2020 and no trend can be "
                   "calculated yet.")
    st.write("")
    columns = st.columns(3)
    for i, metric in enumerate(c.METRICS):
        with columns[i % 3]:
            st.markdown(f"**{metric['label']}**  \n:gray[{metric['better']} is better]")
            chart = metric_chart(history, metric)
            if chart is not None:
                st.altair_chart(chart, width="stretch")
            elif metric["id"] == "MET-07" and (history.plant_related_debt == 0).any():
                st.caption("No building debt reported, so there is no ratio to show.")
            else:
                st.caption("Not available for any year.")
    spans = [f"FY{y} covers {n:.0f} years" for y, n in zip(history.fiscal_year, history.met_04_trend_years)
             if not c.missing(n)]
    if spans:
        st.caption(f"Enrollment trend: {c.join_words(spans)}.")
    ratios = history[[m["value"] for m in c.METRICS if m["kind"] == "ratio"]].astype(float)
    if (ratios > c.RATIO_DISPLAY_CAP).any().any():
        st.caption(f"Ratios above {c.RATIO_DISPLAY_CAP} are shown as {c.RATIO_DISPLAY_CAP}+ and drawn at "
                   f"{c.RATIO_DISPLAY_CAP}.")
    with st.expander("Show these numbers as a table"):
        scored = history.score_status != "SYSTEM_REPORTING"
        table = {"Composite score": [("–" if c.missing(s) else f"{s:.0f}{' (partial)' if p else ''}")
                                     for s, p in zip(history.composite_score, history.is_partial)],
                 "Band": ["–" if c.missing(b) else b for b in history.band]}
        for m in c.METRICS + c.CONTEXT_METRICS:
            table[m["label"]] = [c.plain(c.show(v, m["kind"])) if ok else "–"
                                 for v, ok in zip(history[m["value"]], scored)]
        st.table(pd.DataFrame(table, index=[f"FY{y}" for y in history.fiscal_year]).T)


history, row = choose_school()
header(history, row)
if c.missing(row.composite_score):
    facts(row)
    st.warning(c.unscored_reason(row), icon=":material/info:")
    if row.has_finance_data and row.score_status != "SYSTEM_REPORTING":
        metrics_table(row)
        context_metrics(row)
else:
    card, rest = st.columns([1, 2], vertical_alignment="center", gap="large")
    with card:
        score_card(row)
    with rest:
        facts(row)
    if row.is_partial:
        st.info(c.partial_reason(row), icon=":material/info:")
    metrics_table(row)
    context_metrics(row)
flag_list(row)
if history.composite_score.notna().any():
    trends(history)
if row.has_finance_data:
    c.provisional_note(row.fiscal_year)
