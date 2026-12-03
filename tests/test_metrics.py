"""指標計算のテスト。"""

from __future__ import annotations

import numpy as np
import pytest

from erm_fpa.metrics import (
    calculate_ermi,
    calculate_rdc,
    calculate_roic,
    calculate_saroic,
    expected_loss,
)


class TestExpectedLoss:
    def test_basic(self) -> None:
        assert expected_loss(0.02, 0.5, 1_000_000) == pytest.approx(10_000)

    def test_zero_pd(self) -> None:
        assert expected_loss(0.0, 0.5, 1_000_000) == 0.0

    @pytest.mark.parametrize("pd_value", [-0.1, 1.1])
    def test_invalid_pd(self, pd_value: float) -> None:
        with pytest.raises(ValueError):
            expected_loss(pd_value, 0.5, 1_000_000)


class TestSaroic:
    def test_matches_article(self) -> None:
        """記事に掲載した industrial_robots の値を再現する。"""
        got = calculate_saroic(5_669_734, 248_000, 35_215_737, 2_965_486)
        assert got == pytest.approx(0.142, abs=5e-4)

    def test_never_exceeds_roic(self) -> None:
        """期待損失と経済資本が正なら、SAROIC は ROIC を超えない。"""
        nopat, el, ic, ec = 1_000_000, 50_000, 10_000_000, 2_000_000
        assert calculate_saroic(nopat, el, ic, ec) <= calculate_roic(nopat, ic)

    def test_equals_roic_when_no_risk(self) -> None:
        """期待損失も経済資本も 0 なら、SAROIC は ROIC に一致する。"""
        nopat, ic = 1_000_000, 10_000_000
        assert calculate_saroic(nopat, 0.0, ic, 0.0) == calculate_roic(nopat, ic)

    def test_negative_economic_capital_rejected(self) -> None:
        with pytest.raises(ValueError):
            calculate_saroic(1_000_000, 0.0, 10_000_000, -1.0)

    def test_zero_denominator_rejected(self) -> None:
        with pytest.raises(ValueError):
            calculate_saroic(1_000_000, 0.0, 0.0, 0.0)


class TestErmi:
    def test_monthly_cycle(self) -> None:
        assert calculate_ermi([30.0]) == pytest.approx(1 / 30)

    def test_empty_rejected(self) -> None:
        with pytest.raises(ValueError):
            calculate_ermi([])


class TestRdc:
    def test_identical_scenarios_give_one(self) -> None:
        """すべてのシナリオが同じなら、RDC は 1 になる。"""
        cf = np.tile(np.array([100.0, 100.0, 100.0]), (50, 1))
        assert calculate_rdc(cf, 0.07) == pytest.approx(1.0)

    def test_volatile_scenarios_give_less(self) -> None:
        rng = np.random.default_rng(0)
        stable = rng.normal(100, 1, (1000, 5))
        volatile = rng.normal(100, 40, (1000, 5))
        assert calculate_rdc(stable, 0.07) > calculate_rdc(volatile, 0.07)

    def test_zero_mean_returns_zero(self) -> None:
        cf = np.zeros((10, 3))
        assert calculate_rdc(cf, 0.07) == 0.0
