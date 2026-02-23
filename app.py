import streamlit as st
from config import SYSTEM_NAME, SYSTEM_VERSION, START_WEIGHT_KG, GOAL_WEIGHT_KG, START_DATE, PRIMARY_GOAL
import performance as perf

st.set_page_config(
    page_title=SYSTEM_NAME,
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .block-container { padding-top: 2rem; padding-bottom: 2rem; }
    hr { border-color: #262730; }
</style>
""", unsafe_allow_html=True)

st.title(SYSTEM_NAME)
st.caption(SYSTEM_VERSION)

st.markdown("---")
st.subheader("System Overview")

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Start Weight", f"{START_WEIGHT_KG} kg")
with c2:
    st.metric("Goal Weight", f"{GOAL_WEIGHT_KG} kg")
with c3:
    st.metric("Start Date", START_DATE.strftime("%d %b %Y"))
with c4:
    st.metric("Target Delta", f"-{round(START_WEIGHT_KG - GOAL_WEIGHT_KG, 1)} kg")

st.markdown("---")
st.subheader("Primary Goal")
st.write(PRIMARY_GOAL)

st.markdown("---")
st.subheader("Live Status")

df_raw = perf.load_data()
df = perf.prepare_data(df_raw)
metrics = perf.get_summary_metrics(df)

if not metrics:
    st.info("No data logged yet. Navigate to Daily Log to record your first entry.")
else:
    s1, s2, s3, s4, s5 = st.columns(5)
    with s1:
        st.metric("Readiness Score", f"{metrics['readiness']} / 100")
    with s2:
        st.metric("Latest Performance", metrics["latest_performance"])
    with s3:
        st.metric(
            "Current Weight",
            f"{metrics['latest_weight']} kg",
            delta=f"{metrics['weight_delta']} kg" if metrics["weight_delta"] is not None else None,
        )
    with s4:
        st.metric("Days Tracked", metrics["days_tracked"])
    with s5:
        st.metric("Total Entries", metrics["total_entries"])

    st.markdown("")
    status_color = "red" if "Overtraining" in metrics["overtraining"] else "green"
    st.markdown(
        f'<p style="color:{status_color}; font-size:0.9rem; font-weight:500;">'
        f'System Status: {metrics["overtraining"]}</p>',
        unsafe_allow_html=True,
    )

st.markdown("---")
st.subheader("Navigation")

nc1, nc2 = st.columns(2)
with nc1:
    st.markdown("**Daily Performance Log**\n\nRecord daily metrics — weight, sleep, nutrition, training volume, and recovery indicators.")
    st.page_link("pages/1_Daily_Log.py", label="Open Daily Log")
with nc2:
    st.markdown("**Weekly Metrics Dashboard**\n\nReview performance scores, rolling averages, readiness, overtraining status, and trend analysis.")
    st.page_link("pages/2_Weekly_Dashboard.py", label="Open Dashboard")