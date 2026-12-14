"""Interactive dashboard:   streamlit run app.py
Reads the DuckDB warehouse built by `python -m scripts.run_pipeline` (path override: RIA_DB)."""
import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import dashboard_data
from artist_profile.builder import build_profiles
from database.connection import connect
from ingestion.config import ROOT
from scripts.build_static_dashboard import LIMITS

DB_PATH = Path(os.getenv("RIA_DB", ROOT / "warehouse.duckdb"))
WHITE, GREY, DIM = "#f0f0f0", "#9a9a9a", "#6b6b6b"
TYPE_COLOUR = {"album": WHITE, "ep": "#b5b5b5", "single": "#777777"}

st.set_page_config(page_title="Release Impact Tracker", layout="wide")


@st.cache_data(show_spinner=False)
def load(db_path, modified):
    con = connect(db_path, read_only=True)
    try:
        return dashboard_data.load_dashboard_data(con), build_profiles(con)
    finally:
        con.close()


def uplift_chart(rows, title):
    if not rows:
        st.caption(f"{title}: not enough data.")
        return
    df = pd.DataFrame(rows)
    fig = go.Figure(go.Bar(
        y=df["segment"], x=df["median_uplift"] - 1, base=1, orientation="h",
        marker_color=[DIM if low else WHITE for low in df["low_sample"]],
        error_x=dict(type="data", symmetric=False, array=df["p75_uplift"] - df["median_uplift"],
                     arrayminus=df["median_uplift"] - df["p25_uplift"], color=GREY),
        customdata=df[["n_releases", "p25_uplift", "p75_uplift"]],
        text=[f"{m:.2f}x (n={n})" for m, n in zip(df["median_uplift"], df["n_releases"])], textposition="outside",
        hovertemplate="%{y}<br>median %{text}<br>middle half: %{customdata[1]} to %{customdata[2]}<extra></extra>"))
    fig.add_vline(x=1, line_dash="dot", line_color=GREY, annotation_text="baseline 1.0x", annotation_position="bottom")
    fig.update_layout(title=title, template="plotly_dark", height=260 + 40 * len(df), margin=dict(l=10, r=40, t=50, b=40),
                      yaxis=dict(autorange="reversed"), xaxis_title="First-week uplift (median, with middle half)",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, width="stretch")


def timeline_chart(data, artist_id):
    pts = dashboard_data.series_for(data, artist_id)
    if len(pts) < 2:
        st.info("No attention data for this artist (see Data quality).")
        return
    df = pd.DataFrame(pts, columns=["date", "views"])
    df["7-day average"] = df["views"].rolling(7, min_periods=1).mean()
    fig = go.Figure([go.Scatter(x=df["date"], y=df["views"], name="Daily views", line=dict(color=DIM, width=1)),
                     go.Scatter(x=df["date"], y=df["7-day average"], name="7-day average", line=dict(color=WHITE, width=2.5))])
    for m in dashboard_data.markers_for(data, artist_id):
        up = f"{m['uplift_ratio']}x uplift" if m["analysable"] and m["uplift_ratio"] else "uplift not measured"
        fig.add_vline(x=pd.Timestamp(m["release_date"]), line_color=TYPE_COLOUR.get(m["record_type"], GREY), line_dash="solid" if m["record_type"] == "album" else "dot")
        fig.add_annotation(x=pd.Timestamp(m["release_date"]), y=1, yref="paper", text=m["record_type"][:1].upper(), showarrow=False,
                           hovertext=f"{m['title']} ({m['record_type']}, {m['label_group']}): {up}", font=dict(color=TYPE_COLOUR.get(m["record_type"], GREY)))
    fig.update_layout(template="plotly_dark", height=380, margin=dict(l=10, r=10, t=30, b=30), yaxis_title="Wikipedia views per day",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", legend=dict(orientation="h", y=1.12))
    st.plotly_chart(fig, width="stretch")


def render(data, profiles):
    s = data["summary"]
    st.title("Release Impact Tracker")
    st.caption(f"How do releases move audience attention, and where is there room to grow? Data from {s['data_from']} to {s['data_to']}.")
    if data["run"]["mode"] == "demo":
        st.warning("DEMO DATA: fictional artists and invented numbers. These are not real results.")
    cols = st.columns(5)
    for col, (value, label) in zip(cols, [(f"{s['median_uplift']}x", "Median first-week uplift"),
                                          (f"{s['pct_meaningful_lift']:.0f}%", "Releases with a meaningful lift (1.25x or more)"),
                                          (f"{s['analysable_releases']} / {s['releases']}", "Releases analysed / in scope"),
                                          (f"{s['artists']}", "Artists tracked"),
                                          (f"{s['median_half_life_days']:.0f} days", "Median time to fade halfway")]):
        col.metric(label, value)
    t1, t2, t3, t4, t5 = st.tabs(["What moves attention", "Artist profile", "Growth opportunities", "Weekly momentum", "Data quality"])
    with t1:
        st.write("First-week uplift = average daily views in days 0 to 6 divided by the average of the 28 days before release. Bars start at the 1.0x baseline; whiskers show the middle half of releases.")
        a, b, c = st.columns(3)
        with a: uplift_chart(data["uplift_by_type"], "By release type")
        with b: uplift_chart(data["uplift_by_label"], "By label group")
        with c: uplift_chart(data["uplift_by_cadence"], "By release cadence")
        st.subheader("Labels compared within each release type")
        lbt = pd.DataFrame(data["label_by_type"])
        if not lbt.empty:
            lbt["cell"] = lbt["median_uplift"].map("{:.2f}x".format) + " (n=" + lbt["n_releases"].astype(str) + ")"
            st.dataframe(lbt.pivot(index="label_group", columns="record_type", values="cell").fillna("-"), width="stretch")
        st.caption("Label groups have different release-type mixes, so compare within a release type, not across the whole table.")
    with t2:
        names = {p.name: p.artist_id for p in profiles.values()}
        choice = st.selectbox("Artist", list(names), key="artist")
        prof = profiles[names[choice]]
        st.write(prof.summary())
        timeline_chart(data, prof.artist_id)
        if prof.releases:
            st.dataframe(pd.DataFrame([{"Release": r.title, "Date": r.release_date, "Type": r.record_type, "Label group": r.label_group,
                                        "First-week uplift": r.uplift_ratio, "Analysed": r.analysable} for r in prof.releases]),
                         hide_index=True, width="stretch")
    with t3:
        opp = pd.DataFrame(data["opportunity"])
        st.write("Artists with above-median attention but a below-median Deezer fan base are candidates for audience growth work.")
        if not opp.empty:
            fig = px.scatter(opp, x="nb_fan", y="avg_daily_views_90d", color="segment", hover_name="artist_name", log_x=True, log_y=True,
                             labels={"nb_fan": "Deezer fans", "avg_daily_views_90d": "Avg daily pageviews (90 days)"}, template="plotly_dark",
                             color_discrete_map={"Growth opportunity": WHITE, "Established": GREY, "Early stage": DIM, "Re-engage fans": "#444444"})
            fig.update_traces(marker=dict(size=11, line=dict(width=1, color=GREY)))
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=460)
            st.plotly_chart(fig, width="stretch")
            st.dataframe(opp[opp["segment"] == "Growth opportunity"][["artist_name", "nb_fan", "avg_daily_views_90d", "views_per_1k_fans"]],
                         hide_index=True, width="stretch")
    with t4:
        spk = {}
        for r in data["weekly_series"]:
            spk.setdefault(r["artist_id"], []).append(r["views"])
        mom = pd.DataFrame(data["momentum"])
        if not mom.empty:
            mom["8 weeks"] = mom["artist_id"].map(lambda i: spk.get(i, []))
            cfg = {"8 weeks": st.column_config.LineChartColumn("8 weeks"), "momentum_pct": st.column_config.NumberColumn("Change (%)", format="%+.1f")}
            st.subheader("Biggest risers")
            st.dataframe(mom.head(5).drop(columns="artist_id"), hide_index=True, column_config=cfg, width="stretch")
            st.subheader("Biggest fallers")
            st.dataframe(mom.tail(5).iloc[::-1].drop(columns="artist_id"), hide_index=True, column_config=cfg, width="stretch")
    with t5:
        a, b = st.columns(2)
        with a:
            st.subheader("Coverage")
            st.dataframe(pd.DataFrame(data["coverage"]).drop(columns="ord"), hide_index=True, width="stretch")
            st.subheader("Automated checks")
            st.dataframe(pd.DataFrame(data["checks"]), hide_index=True, width="stretch")
        with b:
            st.subheader("Read this before using the numbers")
            for item in LIMITS:
                st.markdown("- " + item.replace("<b>", "**").replace("</b>", "**"))


def main():
    if not DB_PATH.exists():
        st.title("Release Impact Tracker")
        st.info("No warehouse found yet. Build the demo warehouse (synthetic data), or run the live pipeline first: `python -m scripts.run_pipeline --mode live`.")
        if st.button("Build the demo warehouse"):
            from scripts.run_pipeline import run
            run("demo", DB_PATH, ROOT / "outputs", ROOT / "docs")
            st.rerun()
        st.stop()
    data, profiles = load(str(DB_PATH), DB_PATH.stat().st_mtime)
    render(data, profiles)


main()
