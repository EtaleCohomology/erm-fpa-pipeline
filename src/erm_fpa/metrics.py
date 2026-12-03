"""ERM × FP&A 統合指標の計算。

本モジュールは、連載記事で提案する3つの指標を実装する。

- SAROIC: Segment-level Adjusted ROIC
- ERMI:   ERM-FPA Integration Index
- RDC:    Risk-adjusted Decision Confidence
"""

from __future__ import annotations

import numpy as np

__all__ = [
    "calculate_ermi",
    "calculate_rdc",
    "calculate_roic",
    "calculate_saroic",
    "calculate_var_es",
    "expected_loss",
]


def expected_loss(pd_value: float, lgd: float, ead: float) -> float:
    """期待損失を計算する。

    EL = PD x LGD x EAD

    Args:
        pd_value: デフォルト確率（0 以上 1 以下）
        lgd: デフォルト時損失率（0 以上 1 以下）
        ead: デフォルト時エクスポージャー（正の値）

    Returns:
        期待損失額
    """
    if not 0.0 <= pd_value <= 1.0:
        raise ValueError("PD は 0 以上 1 以下である必要があります")
    if not 0.0 <= lgd <= 1.0:
        raise ValueError("LGD は 0 以上 1 以下である必要があります")
    if ead < 0.0:
        raise ValueError("EAD は 0 以上である必要があります")
    return pd_value * lgd * ead


def calculate_var_es(
    pd_value: float,
    lgd: float,
    ead: float,
    confidence: float = 0.95,
    n_sim: int = 100_000,
    seed: int | None = None,
) -> tuple[float, float]:
    """Monte Carlo シミュレーションで VaR と Expected Shortfall を計算する。

    Returns:
        (VaR, ES) の組
    """
    rng = np.random.default_rng(seed)
    defaults = rng.binomial(1, pd_value, n_sim)
    losses = defaults * lgd * ead
    var = float(np.percentile(losses, confidence * 100))
    tail = losses[losses >= var]
    es = float(tail.mean()) if tail.size else var
    return var, es


def calculate_roic(nopat: float, invested_capital: float) -> float:
    """投下資本利益率を計算する。"""
    if invested_capital <= 0.0:
        raise ValueError("投下資本は正の値である必要があります")
    return nopat / invested_capital


def calculate_saroic(
    nopat: float,
    expected_loss_amount: float,
    invested_capital: float,
    economic_capital: float,
) -> float:
    """Segment-level Adjusted ROIC を計算する。

    SAROIC = (NOPAT - EL) / (投下資本 + 経済資本)

    分子から期待損失を引き、分母に経済資本を足すことで、
    リスクを両側から織り込む。
    """
    denominator = invested_capital + economic_capital
    if denominator <= 0.0:
        raise ValueError("投下資本と経済資本の合計は正の値である必要があります")
    if economic_capital < 0.0:
        raise ValueError("経済資本は 0 以上である必要があります")
    return (nopat - expected_loss_amount) / denominator


def calculate_ermi(reflection_days: np.ndarray | list[float]) -> float:
    """ERM-FPA Integration Index を計算する。

    ERMI = 1 / 平均反映日数

    Args:
        reflection_days: リスク認識から財務反映までの日数の配列

    Returns:
        ERMI。値が大きいほど、統合の度合いが高い。
    """
    days = np.asarray(reflection_days, dtype=float)
    if days.size == 0:
        raise ValueError("反映日数の配列が空です")
    mean_days = days.mean()
    if mean_days <= 0.0:
        raise ValueError("平均反映日数は正の値である必要があります")
    return 1.0 / mean_days


def calculate_rdc(
    cash_flows_per_scenario: np.ndarray,
    discount_rate: float,
) -> float:
    """Risk-adjusted Decision Confidence を計算する。

    RDC = 1 - (シナリオ別 NPV の標準偏差) / |シナリオ別 NPV の平均|

    Args:
        cash_flows_per_scenario: shape (n_scenarios, n_periods)
        discount_rate: 割引率

    Returns:
        RDC。1 に近いほど判断が頑健。
    """
    cf = np.asarray(cash_flows_per_scenario, dtype=float)
    if cf.ndim != 2:
        raise ValueError("キャッシュフローは 2 次元配列である必要があります")
    _, n_periods = cf.shape
    discount_factors = (1.0 + discount_rate) ** np.arange(1, n_periods + 1)
    npv = (cf / discount_factors).sum(axis=1)
    mean_npv = npv.mean()
    if abs(mean_npv) < 1e-9:
        return 0.0
    return float(1.0 - npv.std() / abs(mean_npv))
