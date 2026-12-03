# backend/main.py - FastAPI WebSocket サーバー
from datetime import datetime
from typing import final

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="ERM x FP&A Real-time Integration API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@final
class RiskEvent(BaseModel):
    """ERM 部門が捉えたリスクイベント(継承禁止、API 入力スキーマ)"""

    event_id: str
    event_type: str  # cyber, supply_chain, fx, regulatory, etc.
    severity: float = Field(ge=0.0, le=1.0)  # 重要度 0-1
    affected_segments: list[str]
    estimated_pd: float = Field(ge=0.0, le=1.0)  # 発生確率
    estimated_lgd: float = Field(ge=0.0, le=1.0)  # デフォルト時損失率
    estimated_ead: float = Field(ge=0.0)  # デフォルト時エクスポージャー(円)
    detected_at: datetime
    parent_event_id: str | None = None


@final
class FinancialUpdate(BaseModel):
    """財務モデルの更新後数値(継承禁止、API 出力スキーマ)"""

    segment: str
    revenue_forecast_change: float  # 売上予測変動(%)
    operating_profit_change: float
    saroic_before: float
    saroic_after: float
    ermi: float
    rdc: float
    timestamp: datetime


class ConnectionManager:
    """WebSocket 接続管理"""

    def __init__(self) -> None:
        self.active_connections: set[WebSocket] = set()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        self.active_connections.discard(websocket)

    async def broadcast(self, message: dict) -> None:
        """全接続クライアントへプッシュ"""
        disconnected: set[WebSocket] = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.add(connection)
        for conn in disconnected:
            self.active_connections.discard(conn)


manager = ConnectionManager()


@app.websocket("/ws/dashboard")
async def websocket_endpoint(websocket: WebSocket) -> None:
    """経営ダッシュボード用 WebSocket エンドポイント"""
    await manager.connect(websocket)
    try:
        while True:
            # クライアントからの ping を受信(接続維持)
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@app.post("/api/risk-event")
async def receive_risk_event(event: RiskEvent) -> dict[str, int | str]:
    """ERM 部門からリスクイベント受信 → 財務モデル更新 → WebSocket プッシュ"""
    # ステップ1: リスクイベントを財務モデルのドライバーに変換
    financial_impact = calculate_financial_impact(event)

    # ステップ2: SAROIC・ERMI・RDC を再計算
    update = recalculate_metrics(financial_impact)

    # ステップ3: 全接続クライアントに WebSocket でプッシュ
    await manager.broadcast(
        {
            "type": "financial_update",
            "data": update.model_dump(mode="json"),
        }
    )

    return {"status": "broadcasted", "connections": len(manager.active_connections)}


def calculate_financial_impact(event: RiskEvent) -> dict[str, object]:
    """リスクイベント → 財務インパクト変換(本記事第14.2.3節の対応表ベース)"""
    el = event.estimated_pd * event.estimated_lgd * event.estimated_ead

    # リスク種類ごとの影響度合い(係数は業界・企業特性で調整)
    impact_coefficients: dict[str, dict[str, float]] = {
        "cyber": {"revenue": -0.005, "opex": +0.02, "extraordinary_loss": +1.0},
        "supply_chain": {"revenue": -0.03, "cogs": +0.02, "inventory": +0.05},
        "fx": {"revenue": -0.02, "cogs": -0.01},
        "regulatory": {"revenue": -0.05, "opex": +0.01},
    }

    coef = impact_coefficients.get(event.event_type, {})
    return {
        "event_id": event.event_id,
        "expected_loss": el,
        "affected_segments": event.affected_segments,
        "coefficients": coef,
    }


def recalculate_metrics(impact: dict[str, object]) -> FinancialUpdate:
    """SAROIC・ERMI・RDC を再計算(簡略化版)

    以下の数値は、画面の動きを見るためのデモ用の固定値です。
    """
    # 実際は本記事第12章の Python パイプラインを呼び出す
    affected = impact["affected_segments"]
    coef = impact["coefficients"]
    assert isinstance(affected, list)
    assert isinstance(coef, dict)
    revenue_change = coef.get("revenue", 0.0) * 100 if coef else 0.0

    return FinancialUpdate(
        segment=affected[0] if affected else "unknown",
        revenue_forecast_change=revenue_change,
        operating_profit_change=-2.3,
        saroic_before=0.085,
        saroic_after=0.072,
        ermi=0.033,
        rdc=0.58,
        timestamp=datetime.now(),
    )
