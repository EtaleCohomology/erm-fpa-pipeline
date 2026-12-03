"""CSV を読み込み、セグメントごとに SAROIC を計算する。"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from erm_fpa.metrics import calculate_ermi, calculate_roic, calculate_saroic
from erm_fpa.models import SaroicResult

__all__ = ["build_ermi_summary", "build_saroic_table", "load_data"]

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load_data(data_dir: Path | None = None) -> dict[str, pd.DataFrame]:
    """サンプルデータを読み込む。"""
    d = data_dir or DATA_DIR
    return {
        "pl": pd.read_csv(d / "segments_pl.csv", parse_dates=["month"]),
        "risk": pd.read_csv(d / "risk_register.csv"),
        "timeline": pd.read_csv(
            d / "risk_timeline.csv", parse_dates=["recognize_date", "reflect_date"]
        ),
        "capital": pd.read_csv(d / "capital_allocation.csv"),
        "fx": pd.read_csv(d / "fx_rates.csv", parse_dates=["month"]),
        "regulatory": pd.read_csv(d / "regulatory_events.csv", parse_dates=["date"]),
    }


def build_saroic_table(data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """セグメントごとに ROIC と SAROIC を計算する。"""
    risk = data["risk"].copy()
    risk["EL"] = risk["PD"] * risk["LGD"] * risk["EAD"]
    el = risk.groupby("segment")["EL"].sum()

    cap = data["capital"].set_index("segment")

    rows: list[SaroicResult] = []
    for seg, c in cap.iterrows():
        rows.append(
            SaroicResult(
                segment=str(seg),
                roic=calculate_roic(c["nopat_annual"], c["invested_capital"]),
                saroic=calculate_saroic(
                    c["nopat_annual"],
                    el[seg],
                    c["invested_capital"],
                    c["economic_capital"],
                ),
                wacc=c["wacc"],
            )
        )

    return pd.DataFrame(
        [
            {
                "segment": r.segment,
                "ROIC": r.roic,
                "SAROIC": r.saroic,
                "risk_drag": r.risk_drag,
                "WACC": r.wacc,
                "creates_value": r.creates_value,
            }
            for r in rows
        ]
    )


def build_ermi_summary(data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """リスク認識から財務反映までの日数と、ERMI を集計する。

    全体と、セグメントごとの両方を返す。
    """
    tl = data["timeline"].copy()
    tl["lag_days"] = (tl["reflect_date"] - tl["recognize_date"]).dt.days

    rows = [
        {
            "scope": "全社",
            "count": len(tl),
            "mean_lag_days": tl["lag_days"].mean(),
            "median_lag_days": tl["lag_days"].median(),
            "ERMI": calculate_ermi(tl["lag_days"].to_numpy()),
        }
    ]
    for segment, group in tl.groupby("segment"):
        rows.append(
            {
                "scope": str(segment),
                "count": len(group),
                "mean_lag_days": group["lag_days"].mean(),
                "median_lag_days": group["lag_days"].median(),
                "ERMI": calculate_ermi(group["lag_days"].to_numpy()),
            }
        )
    return pd.DataFrame(rows)
