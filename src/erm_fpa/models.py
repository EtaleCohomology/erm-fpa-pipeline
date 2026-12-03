"""データモデル。

外部からの入力は Pydantic v2 で検証し、内部の計算には
frozen な dataclass を使う。
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import final

from pydantic import BaseModel, Field

__all__ = ["RiskEvent", "SaroicResult", "SegmentCapital", "SegmentFinancials"]


@final
class RiskEvent(BaseModel):
    """ERM 部門が捉えたリスクイベント（API の入力スキーマ）。"""

    event_id: str
    event_type: str
    severity: float = Field(ge=0.0, le=1.0)
    affected_segments: list[str]
    estimated_pd: float = Field(ge=0.0, le=1.0)
    estimated_lgd: float = Field(ge=0.0, le=1.0)
    estimated_ead: float = Field(ge=0.0)
    detected_at: datetime
    parent_event_id: str | None = None


@final
@dataclass(frozen=True)
class SegmentFinancials:
    """セグメントの財務数値（内部計算用）。"""

    segment: str
    nopat: float
    expected_loss: float


@final
@dataclass(frozen=True)
class SegmentCapital:
    """セグメントに配賦された資本（内部計算用）。"""

    segment: str
    invested_capital: float
    economic_capital: float

    def __post_init__(self) -> None:
        if self.invested_capital <= 0.0:
            raise ValueError("投下資本は正の値である必要があります")
        if self.economic_capital < 0.0:
            raise ValueError("経済資本は 0 以上である必要があります")


@final
@dataclass(frozen=True)
class SaroicResult:
    """SAROIC の計算結果。"""

    segment: str
    roic: float
    saroic: float
    wacc: float

    @property
    def creates_value(self) -> bool:
        """リスクを織り込んだうえで、資本コストを上回っているか。"""
        return self.saroic >= self.wacc

    @property
    def risk_drag(self) -> float:
        """ROIC から SAROIC への低下幅。"""
        return self.roic - self.saroic
