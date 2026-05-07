from datetime import datetime
from pydantic import BaseModel


class MarketOut(BaseModel):
    id: str
    question: str | None
    category: str | None
    resolution_dt: datetime | None
    status: str
    outcomes_json: list | dict | None

    model_config = {"from_attributes": True}


class MarketListOut(BaseModel):
    items: list[MarketOut]
    total: int


class OrderBookLevel(BaseModel):
    price: float
    size: float


class OrderBookOut(BaseModel):
    market_id: str
    bids: list[OrderBookLevel]
    asks: list[OrderBookLevel]
    mid: float | None
    imbalance: float | None
    timestamp: datetime


class PricePointOut(BaseModel):
    time: datetime
    price: float
    best_bid: float | None
    best_ask: float | None
