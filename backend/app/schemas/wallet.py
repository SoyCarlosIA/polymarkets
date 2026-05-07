from datetime import datetime
from pydantic import BaseModel


class WalletOut(BaseModel):
    address: str
    display_name: str | None
    win_rate_30d: float | None
    roi_30d: float | None
    sharpe_30d: float | None
    kelly_edge: float | None
    total_volume: float | None
    trade_count: int
    score: float | None
    scored_at: datetime | None
    is_followed: bool = False

    model_config = {"from_attributes": True}


class WalletLeaderboardOut(BaseModel):
    items: list[WalletOut]
    total: int


class WalletPositionOut(BaseModel):
    id: int
    market_id: str
    entry_price: float | None
    current_price: float | None
    size: float | None
    pnl: float | None
    opened_at: datetime | None
    closed_at: datetime | None

    model_config = {"from_attributes": True}
