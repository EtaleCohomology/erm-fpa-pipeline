"""RDC のシナリオ生成のテスト。記事に掲載した RDC を再現する。"""

from __future__ import annotations

import numpy as np
import pytest

from erm_fpa.scenarios import build_rdc_table, generate_cash_flow_scenarios

EXPECTED_RDC = {
    "industrial_robots": 0.78,
    "semiconductor_eq": 0.42,
    "medical_precision": 0.85,
    "automotive_parts": 0.55,
}


@pytest.mark.parametrize("segment", EXPECTED_RDC)
def test_rdc_matches_article(segment: str) -> None:
    table = build_rdc_table().set_index("segment")
    assert table.loc[segment, "RDC"] == pytest.approx(EXPECTED_RDC[segment], abs=0.005)


def test_scenario_shape() -> None:
    cf = generate_cash_flow_scenarios(
        100.0,
        0.03,
        0.1,
        0.05,
        0.05,
        0.3,
        n_scenarios=50,
        n_periods=5,
        rng=np.random.default_rng(0),
    )
    assert cf.shape == (50, 5)


def test_no_risk_means_full_confidence() -> None:
    cf = generate_cash_flow_scenarios(
        100.0,
        0.0,
        0.0,
        0.0,
        0.0,
        0.0,
        n_scenarios=10,
        n_periods=5,
        rng=np.random.default_rng(0),
    )
    assert np.allclose(cf, 100.0)


def test_invalid_probability() -> None:
    with pytest.raises(ValueError):
        generate_cash_flow_scenarios(100.0, 0.0, 0.0, 0.0, 1.5, 0.0)
