"""リスク反映日数のテスト。記事に掲載した統計を再現する。"""

from __future__ import annotations

import pytest

from erm_fpa.pipeline import build_ermi_summary, load_data

# 記事の第7章に掲載した統計
EXPECTED_STATS = {
    "count": 30,
    "mean": 87.4,
    "std": 12.3,
    "min": 62.0,
    "25%": 78.0,
    "50%": 89.0,
    "75%": 95.0,
    "max": 115.0,
}


@pytest.fixture(scope="module")
def lag_days():
    tl = load_data()["timeline"].copy()
    return (tl["reflect_date"] - tl["recognize_date"]).dt.days


def test_count(lag_days) -> None:
    assert len(lag_days) == EXPECTED_STATS["count"]


@pytest.mark.parametrize("key", ["mean", "std", "min", "25%", "50%", "75%", "max"])
def test_matches_article(lag_days, key: str) -> None:
    got = lag_days.describe()[key]
    assert got == pytest.approx(EXPECTED_STATS[key], abs=0.05)


def test_r001_exists() -> None:
    """演習1で参照するリスクID が存在する。"""
    tl = load_data()["timeline"]
    assert "R001" in set(tl["risk_id"])


def test_ermi_matches_mean(lag_days) -> None:
    """ERMI は平均反映日数の逆数である。"""
    summary = build_ermi_summary(load_data()).set_index("scope")
    assert summary.loc["全社", "ERMI"] == pytest.approx(1 / 87.4, abs=1e-5)


def test_all_reflections_after_recognition() -> None:
    """財務反映日は、必ずリスク認識日より後である。"""
    tl = load_data()["timeline"]
    assert (tl["reflect_date"] > tl["recognize_date"]).all()
