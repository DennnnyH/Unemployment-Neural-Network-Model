"""Download macro series and build the quarterly feature set from 1970.

FRED series supply unemployment, claims, payrolls, yields, GDP, and the Baa yield.
The S&P 500 comes from Yahoo Finance because FRED's SP500 series starts in 2016.
Changes and lags are computed here; they are not separate downloads.

Put the key in .env as FRED_API_KEY=...
"""

from pathlib import Path

import os

import numpy as np
import pandas as pd
import yfinance as yf
from dotenv import load_dotenv
from fredapi import Fred

START = "1970-01-01"
LAGS = (1, 2, 3, 4)
OUT = Path("data/quarterly_features.csv")

FRED_SERIES = {
    "unrate": "UNRATE",
    "claims": "ICSA",
    "payroll": "PAYEMS",
    "gs10": "GS10",
    "tb3ms": "TB3MS",
    "gdp": "GDPC1",
    "baa": "BAA",
}


def to_quarter(series: pd.Series) -> pd.Series:
    """Average a series inside each calendar quarter and label it quarter-end."""
    quarterly = series.resample("QE").mean()
    quarterly.index = quarterly.index.to_period("Q").to_timestamp("Q")
    return quarterly


def log_change(level: pd.Series) -> pd.Series:
    return pd.Series(np.log(level.clip(lower=1e-12).to_numpy()), index=level.index).diff()


def add_lags(frame: pd.DataFrame, column: str, prefix: str) -> None:
    for lag in LAGS:
        frame[f"{prefix}_l{lag}"] = frame[column].shift(lag)


def main() -> None:
    load_dotenv()
    api_key = os.getenv("FRED_API_KEY")
    if not api_key:
        raise SystemExit("Set FRED_API_KEY in .env, then run this script again.")

    fred = Fred(api_key=api_key)
    levels = {}
    for name, series_id in FRED_SERIES.items():
        raw = fred.get_series(series_id, observation_start=START)
        raw.index = pd.to_datetime(raw.index)
        levels[name] = to_quarter(raw.astype(float))
        print(f"{series_id:8} {raw.index.min().date()} -> {raw.index.max().date()}  n={raw.notna().sum()}")

    prices = yf.download("^GSPC", start=START, interval="1d", auto_adjust=True, progress=False)
    close = prices["Close"]
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]
    close.index = pd.to_datetime(close.index)
    spx = to_quarter(close.astype(float))
    print(f"{'SPX':8} {close.index.min().date()} -> {close.index.max().date()}  n={close.notna().sum()}")

    q = pd.DataFrame(
        {
            "unrate": levels["unrate"],
            "claims": levels["claims"],
            "payroll": levels["payroll"],
            "slope": levels["gs10"] - levels["tb3ms"],
            "gdp": levels["gdp"],
            "credit_spread": levels["baa"] - levels["gs10"],
            "spx": spx,
        }
    ).sort_index()

    q["unrate_change"] = q["unrate"].diff()
    q["claims_log_change"] = log_change(q["claims"])
    q["payroll_log_change"] = log_change(q["payroll"])
    q["slope_change"] = q["slope"].diff()
    q["gdp_log_change"] = log_change(q["gdp"])
    q["credit_spread_change"] = q["credit_spread"].diff()
    q["spx_log_change"] = log_change(q["spx"])

    # Predict next quarter's unemployment rate. Features use information through t.
    q["target_unrate"] = q["unrate"].shift(-1)

    add_lags(q, "unrate_change", "unrate_change")
    add_lags(q, "claims_log_change", "claims_log_change")
    add_lags(q, "payroll_log_change", "payroll_log_change")
    add_lags(q, "slope_change", "slope_change")
    add_lags(q, "gdp_log_change", "gdp_log_change")
    add_lags(q, "credit_spread_change", "credit_spread_change")
    add_lags(q, "spx_log_change", "spx_log_change")

    feature_cols = (
        ["unrate", "slope", "credit_spread"]
        + [f"unrate_change_l{lag}" for lag in LAGS]
        + [f"claims_log_change_l{lag}" for lag in LAGS]
        + [f"payroll_log_change_l{lag}" for lag in LAGS]
        + [f"slope_change_l{lag}" for lag in LAGS]
        + [f"gdp_log_change_l{lag}" for lag in LAGS]
        + [f"credit_spread_change_l{lag}" for lag in LAGS]
        + [f"spx_log_change_l{lag}" for lag in LAGS]
    )
    model = q[feature_cols + ["target_unrate"]].dropna()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    model.to_csv(OUT, index_label="date")
    print(f"Wrote {len(model)} quarters to {OUT}")
    print(f"Sample window: {model.index.min().date()} -> {model.index.max().date()}")


if __name__ == "__main__":
    main()
