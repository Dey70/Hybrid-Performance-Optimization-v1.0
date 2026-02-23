import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from datetime import date
from config import SYSTEM_NAME
import performance as perf

st.set_page_config(
    page_title=f"Daily Log — {SYSTEM_NAME}",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("Daily Performance Log")
st.caption("Record today's metrics. All fields are required.")
st.markdown("---")

with st.form("daily_log_form", clear_on_submit=True):

    st.subheader("Date")
    entry_date = st.date_input("Log Date", value=date.today(), label_visibility="collapsed")

    st.markdown("---")
    st.subheader("Body Metrics")
    bm1, bm2, bm3 = st.columns(3)
    with bm1:
        body_weight = st.number_input("Body Weight (kg)", min_value=30.0, max_value=250.0, value=75.0, step=0.1)
    with bm2:
        calories = st.number_input("Calories (kcal)", min_value=0, max_value=10000, value=2200, step=50)
    with bm3:
        protein = st.number_input("Protein (g)", min_value=0.0, max_value=500.0, value=160.0, step=5.0)

    st.markdown("---")
    st.subheader("Sleep and Recovery")
    sr1, sr2, sr3 = st.columns(3)
    with sr1:
        sleep_hours = st.number_input("Sleep Hours", min_value=0.0, max_value=24.0, value=7.5, step=0.25)
    with sr2:
        mood = st.slider("Mood (1 = very low, 5 = excellent)", min_value=1, max_value=5, value=3)
    with sr3:
        fatigue = st.slider("Fatigue (1 = fresh, 5 = exhausted)", min_value=1, max_value=5, value=2)

    st.markdown("---")
    st.subheader("Training")
    tr1, tr2, tr3 = st.columns(3)
    with tr1:
        volume = st.number_input(
            "Workout Volume (sets x reps x load kg)",
            min_value=0.0, value=5000.0, step=100.0,
            help="Example: 4 sets x 8 reps x 100 kg = 3200",
        )
    with tr2:
        cardio_distance = st.number_input("Cardio Distance (km)", min_value=0.0, max_value=200.0, value=0.0, step=0.1)
    with tr3:
        cardio_time = st.number_input("Cardio Duration (minutes)", min_value=0.0, max_value=600.0, value=0.0, step=1.0)

    st.markdown("")
    submitted = st.form_submit_button("Submit Entry")

    if submitted:
        perf.save_entry({
            "date": str(entry_date),
            "weight": body_weight,
            "sleep": sleep_hours,
            "calories": calories,
            "protein": protein,
            "volume": volume,
            "cardio_distance": cardio_distance,
            "cardio_time": cardio_time,
            "mood": mood,
            "fatigue": fatigue,
        })
        st.success(f"Entry logged for {entry_date.strftime('%d %b %Y')}.")

st.markdown("---")
st.subheader("Recent Entries")

df = perf.load_data()
if df.empty:
    st.info("No entries logged yet.")
else:
    st.dataframe(
        df[perf.COLUMNS].sort_values("date", ascending=False).head(14),
        use_container_width=True,
        hide_index=True,
    )