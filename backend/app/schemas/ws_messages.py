from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel


class SubscribeMessage(BaseModel):
    type: Literal["subscribe"] = "subscribe"
    channels: list[str]
    market_ids: list[str] = []


class PriceTickMessage(BaseModel):
    type: Literal["price_tick"] = "price_tick"
    market_id: str
    outcome_index: int
    price: float
    best_bid: float | None
    best_ask: float | None
    spread: float | None
    ts: datetime


class OrderBookMessage(BaseModel):
    type: Literal["orderbook_update"] = "orderbook_update"
    market_id: str
    bids: list[dict]
    asks: list[dict]
    imbalance: float | None
    ts: datetime


class AnomalyMessage(BaseModel):
    type: Literal["anomaly"] = "anomaly"
    id: int
    anomaly_type: str
    market_id: str | None
    severity: int
    z_score: float | None
    details: dict | None
    ts: datetime


class HILItemMessage(BaseModel):
    type: Literal["hil_item"] = "hil_item"
    id: str
    market_id: str | None
    strategy: str | None
    direction: str | None
    confidence: float | None
    expected_edge: float | None
    recommended_size: float | None
    recommended_price: float | None
    expires_in_seconds: int
    ts: datetime


class HILExpiredMessage(BaseModel):
    type: Literal["hil_expired"] = "hil_expired"
    id: str
    ts: datetime
