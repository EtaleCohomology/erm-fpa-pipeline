"""パイプラインのテスト。記事に掲載した数値を再現する。"""

from __future__ import annotations

import pytest

from erm_fpa.pipeline import build_saroic_table, load_data

EXPECTED = {
    "industrial_robots": (0.161, 0.142),
    "semiconductor_eq": (0.138, 0.087),
    "medical_precision": (0.123, 0.115),
    "automotive_parts": (0.095, 0.061),
}


@pytest.fixture(scope="module")
def table():
    return build_saroic_table(load_data()).set_index("segment")


@pytest.mark.parametrize(("segment", "expected"), EXPECTED.items())
def test_matches_article(table, segment: str, expected: tuple[float, float]) -> None:
    roic, saroic = expected
    assert table.loc[segment, "ROIC"] == pytest.approx(roic, abs=5e-4)
    assert table.loc[segment, "SAROIC"] == pytest.approx(saroic, abs=5e-4)


def test_only_automotive_destroys_value(table) -> None:
    assert not table.loc["automotive_parts", "creates_value"]
    assert table.loc["industrial_robots", "creates_value"]


def test_expected_loss_matches_register(table) -> None:
    """risk_register.csv の EL 合計が、記事の値と一致する。"""
    risk = load_data()["risk"]
    el = (risk["PD"] * risk["LGD"] * risk["EAD"]).groupby(risk["segment"]).sum()
    assert el["industrial_robots"] == pytest.approx(248_000, abs=1)
    assert el["semiconductor_eq"] == pytest.approx(412_000, abs=1)
    assert el["medical_precision"] == pytest.approx(89_000, abs=1)
    assert el["automotive_parts"] == pytest.approx(156_000, abs=1)
