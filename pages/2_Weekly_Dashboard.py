import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import matplotlib.pyplot as plt
from config import SYSTEM_NAME
import performance as perf

ROLLING_WINDOW = perf.ROLLING_WINDOW

st.set_page_config(
    page_title=f"Dashboard — {SYSTEM_NAME}",
    layout="wide",
    initial_sidebar_state="expanded",
)

PLOT_STYLE = {
    "figure.facecolor": "#0e1117",
    "axes.facecolor": "#0e1117",
    "axes.edgecolor": "#3a3a3a",
    "axes.labelcolor": "#c0c0c0",
    "text.color": "#c0c0c0",
    "xtick.color": "#888888",
    "ytick.color": "#888888",
    "grid.color": "#1e1e2e",
    "grid.linestyle": "--",
    "grid.linewidth": 0.5,
    "lines.linewidth": 1.6,
    "font.size": 9,
}

COLORS = ["#4a9eff", "#ff6b6b", "#50fa7b", "#ffb347"]


def apply_style():
    plt.rcParams.update(PLOT_STYLE)


def make_line_chart(df, cols, labels, title, ylabel):
    apply_style()
    fig, ax = plt.subplots(figsize=(9, 3))
    for i, col in enumerate(cols):
        if col in df.columns:
            ax.plot(df["date"], df[col], label=labels[i], color=COLORS[i % len(COLORS)])
    ax.set_title(title, fontsize=10, fontweight="bold", pad=8)
    ax.set_ylabel(ylabel)
    ax.legend(fontsize=8, framealpha=0.2)
    ax.grid(True)
    ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    return fig


def make_corr_matrix(df, cols):
    apply_style()
    corr = df[cols].corr()
    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(corr.values, cmap="RdYlGn", vmin=-1, vmax=1, aspect="auto")
    labels = [c.replace("_", " ") for c in cols]
    ax.set_xticks(range(len(cols)))
    ax.set_yticks(range(len(cols)))
    ax.set_xticklabels(labels, fontsize=7, rotation=30, ha="right")
    ax.set_yticklabels(labels, fontsize=7)
    for i in range(len(cols)):
        for j in range(len(cols)):
            ax.text(j, i, f"{corr.values[i, j]:.2f}", ha="center", va="center",
                    fontsize=6.5, color="white")
    plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    ax.set_title("Correlation Matrix", fontsize=10, fontweight="bold", pad=8)
    fig.tight_layout()
    return fig


st.title("Weekly Metrics Dashboard")
st.caption(f"Rolling window: {ROLLING_WINDOW} days")
st.markdown("---")

df_raw = perf.load_data()

if df_raw.empty:
    st.info("No data available. Log entries on the Daily Log page to populate this dashboard.")
    st.stop()

df = perf.prepare_data(df_raw)
readiness = perf.calculate_readiness(df)
overtraining = perf.check_overtraining(df)

st.subheader("Performance Indicators")

m1, m2, m3, m4 = st.columns(4)
with m1:
    st.metric("Readiness Score", f"{round(readiness, 1)} / 100")
with m2:
    latest_perf = round(df["performance_score"].iloc[-1], 2)
    prev_perf = round(df["performance_score"].iloc[-2], 2) if len(df) > 1 else None
    st.metric("Performance Score", latest_perf,
              delta=round(latest_perf - prev_perf, 2) if prev_perf is not None else None)
with m3:
    latest_w = df["weight"].iloc[-1]
    prev_w = df["weight"].iloc[-2] if len(df) > 1 else None
    st.metric("Current Weight (kg)", latest_w,
              delta=round(latest_w - prev_w, 1) if prev_w is not None else None)
with m4:
    st.metric("7-Day Avg Fatigue", f"{round(df['fatigue'].tail(7).mean(), 2)} / 5")

st.markdown("")
status_color = "red" if "Overtraining" in overtraining else "green"
st.markdown(
    f'<p style="color:{status_color}; font-size:0.9rem; font-weight:500; margin:0;">'
    f'Overtraining Status: {overtraining}</p>',
    unsafe_allow_html=True,
)

st.markdown("---")
st.subheader("Performance Trend")

ch1, ch2 = st.columns(2)
with ch1:
    st.pyplot(make_line_chart(
        df, ["performance_score", "rolling_performance"],
        ["Daily Score", f"{ROLLING_WINDOW}-Day Rolling Avg"],
        "Performance Score", "Score",
    ), use_container_width=True)
with ch2:
    st.pyplot(make_line_chart(
        df, ["fatigue", "rolling_fatigue"],
        ["Daily Fatigue", f"{ROLLING_WINDOW}-Day Rolling Avg"],
        "Fatigue Trend", "Fatigue (1-5)",
    ), use_container_width=True)

st.markdown("---")
st.subheader("Body and Nutrition")

ch3, ch4 = st.columns(2)
with ch3:
    st.pyplot(make_line_chart(
        df, ["weight"], ["Body Weight"],
        "Body Weight Over Time", "kg",
    ), use_container_width=True)
with ch4:
    st.pyplot(make_line_chart(
        df, ["sleep", "mood"], ["Sleep (hrs)", "Mood (1-5)"],
        "Sleep and Mood", "Value",
    ), use_container_width=True)

st.markdown("---")
st.subheader("Correlation Analysis")

corr_cols = [c for c in
    ["performance_score", "weight", "sleep", "fatigue", "mood", "volume", "protein", "cardio_distance"]
    if c in df.columns]

if len(corr_cols) >= 3:
    corr_col, _ = st.columns([1, 1])
    with corr_col:
        st.pyplot(make_corr_matrix(df, corr_cols), use_container_width=True)
else:
    st.info("Log at least 3 variable columns to generate a correlation matrix.")

st.markdown("---")
st.subheader("Full Data Table")

display_cols = [c for c in
    ["date", "weight", "sleep", "calories", "protein", "volume",
     "cardio_distance", "cardio_time", "mood", "fatigue",
     "strength_score", "recovery_score", "cardio_score", "performance_score", "rolling_performance"]
    if c in df.columns]

st.dataframe(
    df[display_cols].sort_values("date", ascending=False),
    use_container_width=True,
    hide_index=True,
)