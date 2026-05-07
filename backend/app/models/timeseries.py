from datetime import datetime
from sqlalchemy import DateTime, Integer, Numeric, SmallInteger, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.storage.database import Base


class PriceTick(Base):
    __tablename__ = "price_ticks"

    time: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    market_id: Mapped[str] = mapped_column(String(66), primary_key=True)
    outcome_index: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    price: Mapped[float | None] = mapped_column(Numeric(6, 4))
    best_bid: Mapped[float | None] = mapped_column(Numeric(6, 4))
    best_ask: Mapped[float | None] = mapped_column(Numeric(6, 4))
    spread: Mapped[float | None] = mapped_column(Numeric(6, 4))


class VolumeTick(Base):
    __tablename__ = "volume_ticks"

    time: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    market_id: Mapped[str] = mapped_column(String(66), primary_key=True)
    volume_1m: Mapped[float | None] = mapped_column(Numeric(18, 6))
    volume_5m: Mapped[float | None] = mapped_column(Numeric(18, 6))
    trade_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)


class OrderBookSnapshot(Base):
    __tablename__ = "orderbook_snapshots"

    time: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    market_id: Mapped[str] = mapped_column(String(66), primary_key=True)
    bid_depth_json: Mapped[list | None] = mapped_column(JSONB)
    ask_depth_json: Mapped[list | None] = mapped_column(JSONB)
    imbalance_ratio: Mapped[float | None] = mapped_column(Numeric(8, 4))


class Trade(Base):
    __tablename__ = "trades"

    tx_hash: Mapped[str] = mapped_column(String(66), primary_key=True)
    time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    market_id: Mapped[str | None] = mapped_column(String(66), index=True)
    wallet_addr: Mapped[str | None] = mapped_column(String(42), index=True)
    side: Mapped[str | None] = mapped_column(String(4))
    outcome_index: Mapped[int | None] = mapped_column(SmallInteger)
    price: Mapped[float | None] = mapped_column(Numeric(6, 4))
    size: Mapped[float | None] = mapped_column(Numeric(18, 6))
    usdc_value: Mapped[float | None] = mapped_column(Numeric(18, 6))
