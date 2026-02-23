import pandas as pd
import numpy as np
import os

DATA_PATH = "data.csv"
ROLLING_WINDOW = 7

COLUMNS = [
    "date", "weight", "sleep", "calories", "protein",
    "volume", "cardio_distance", "cardio_time", "mood", "fatigue",
]

PERFORMANCE_WEIGHTS = {
    "strength": 0.4,
    "cardio": 0.3,
    "recovery": 0.2,
    "protein": 0.1,
}


def load_data() -> pd.DataFrame:
    if not os.path.exists(DATA_PATH):
        return pd.DataFrame(columns=COLUMNS)
    if os.path.getsize(DATA_PATH) == 0:
        return pd.DataFrame(columns=COLUMNS)
    try:
        df = pd.read_csv(DATA_PATH, parse_dates=["date"])
        if df.empty or len(df.columns) == 0:
            return pd.DataFrame(columns=COLUMNS)
        df.sort_values("date", inplace=True)
        df.reset_index(drop=True, inplace=True)
        return df
    except (pd.errors.EmptyDataError, pd.errors.ParserError):
        return pd.DataFrame(columns=COLUMNS)


def save_entry(entry: dict) -> None:
    df = load_data()
    new_row = pd.DataFrame([entry])
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(DATA_PATH, index=False)


def calculate_strength_score(df: pd.DataFrame) -> pd.Series:
    return df["volume"] / (df["weight"] + 1)


def calculate_recovery_score(df: pd.DataFrame) -> pd.Series:
    return df["sleep"] * (6 - df["fatigue"])


def calculate_cardio_score(df: pd.DataFrame) -> pd.Series:
    return df["cardio_distance"] / (df["cardio_time"] + 1)


def calculate_performance_score(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["strength_score"] = calculate_strength_score(df)
    df["recovery_score"] = calculate_recovery_score(df)
    df["cardio_score"] = calculate_cardio_score(df)
    w = PERFORMANCE_WEIGHTS
    df["performance_score"] = (
        w["strength"] * df["strength_score"]
        + w["cardio"] * df["cardio_score"]
        + w["recovery"] * df["recovery_score"]
        + w["protein"] * df["protein"]
    )
    return df


def add_rolling_metrics(df: pd.DataFrame, window: int = ROLLING_WINDOW) -> pd.DataFrame:
    df = df.copy()
    df["rolling_performance"] = df["performance_score"].rolling(window, min_periods=1).mean()
    df["rolling_fatigue"] = df["fatigue"].rolling(window, min_periods=1).mean()
    return df


def calculate_readiness(df: pd.DataFrame) -> float:
    if df.empty:
        return 0.0
    row = df.iloc[-1]
    raw = (
        0.4 * row["recovery_score"]
        + 0.3 * (5 - row["fatigue"])
        + 0.3 * row["sleep"]
    )
    return float(np.clip(raw, 0, 100))


def check_overtraining(df: pd.DataFrame) -> str:
    if len(df) < 7:
        return "Insufficient data (need 7+ days)"
    last7 = df.tail(7)
    if last7["fatigue"].mean() > 4 and last7["performance_score"].mean() < df["performance_score"].mean():
        return "Possible Overtraining - Consider Deload"
    return "Recovery Normal"


def prepare_data(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    df = calculate_performance_score(df)
    df = add_rolling_metrics(df)
    return df


def get_summary_metrics(df: pd.DataFrame) -> dict:
    if df.empty:
        return {}
    latest = df.iloc[-1]
    return {
        "latest_weight": latest["weight"],
        "weight_delta": round(latest["weight"] - df.iloc[-2]["weight"], 1) if len(df) > 1 else None,
        "latest_performance": round(latest["performance_score"], 2),
        "readiness": round(calculate_readiness(df), 1),
        "overtraining": check_overtraining(df),
        "total_entries": len(df),
        "days_tracked": (df["date"].max() - df["date"].min()).days + 1 if len(df) > 1 else 1,
    }