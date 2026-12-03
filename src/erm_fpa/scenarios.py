"""RDC のためのキャッシュフローのシナリオ生成。

セグメントごとに、次の三つの不確実性を重ねて5年分のキャッシュフローを作る。

1. 需要の水準のぶれ(シナリオごとに一度引き、5年間続く)
2. 年ごとのぶれ(毎年独立に引く)
3. リスク事象(毎年一定の確率で起き、起きた年から後の
   キャッシュフローを一定の割合だけ減らす)

基準のキャッシュフローは、年間 NOPAT から期待損失(EL)を引いた値とする。
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from erm_fpa.metrics import calculate_rdc
from erm_fpa.pipeline import DATA_DIR, load_data

__all__ = [
    "build_rdc_table",
    "generate_cash_flow_scenarios",
    "load_scenario_params",
]


def load_scenario_params(data_dir: Path | None = None) -> pd.DataFrame:
    """セグメントごとのシナリオのパラメータを読み込む。"""
    d = data_dir or DATA_DIR
    return pd.read_csv(d / "scenario_params.csv", encoding="utf-8-sig")


def generate_cash_flow_scenarios(
    base_cash_flow: float,
    growth: float,
    level_vol: float,
    annual_vol: float,
    event_prob: float,
    event_severity: float,
    n_scenarios: int = 10_000,
    n_periods: int = 5,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """キャッシュフローのシナリオを作る。

    Returns:
        shape (n_scenarios, n_periods) の配列
    """
    if not 0.0 <= event_prob <= 1.0:
        raise ValueError("event_prob は 0 以上 1 以下である必要があります")
    if not 0.0 <= event_severity <= 1.0:
        raise ValueError("event_severity は 0 以上 1 以下である必要があります")
    g = rng or np.random.default_rng()
    t = np.arange(1, n_periods + 1)
    trend = base_cash_flow * (1.0 + growth) ** t
    level = 1.0 + level_vol * g.standard_normal((n_scenarios, 1))
    annual = 1.0 + annual_vol * g.standard_normal((n_scenarios, n_periods))
    # リスク事象:一度起きたら、その年から後はずっと減る
    hit = g.random((n_scenarios, n_periods)) < event_prob
    happened = np.cumsum(hit, axis=1) > 0
    event = np.where(happened, 1.0 - event_severity, 1.0)
    return trend * level * annual * event


def build_rdc_table(
    data: dict[str, pd.DataFrame] | None = None,
    params: pd.DataFrame | None = None,
    n_scenarios: int = 10_000,
    n_periods: int = 5,
    seed: int = 42,
) -> pd.DataFrame:
    """セグメントごとに RDC を計算する。"""
    data = data or load_data()
    params = params if params is not None else load_scenario_params()
    risk = data["risk"].copy()
    risk["EL"] = risk["PD"] * risk["LGD"] * risk["EAD"]
    el = risk.groupby("segment")["EL"].sum()
    cap = data["capital"].set_index("segment")
    rng = np.random.default_rng(seed)

    rows = []
    for p in params.itertuples(index=False):
        c = cap.loc[p.segment]
        base = float(c["nopat_annual"] - el.get(p.segment, 0.0))
        cf = generate_cash_flow_scenarios(
            base,
            p.growth,
            p.level_vol,
            p.annual_vol,
            p.event_prob,
            p.event_severity,
            n_scenarios=n_scenarios,
            n_periods=n_periods,
            rng=rng,
        )
        rows.append(
            {
                "segment": p.segment,
                "RDC": calculate_rdc(cf, float(c["wacc"])),
                "base_cash_flow": base,
            }
        )
    return pd.DataFrame(rows)
