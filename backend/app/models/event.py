from datetime import datetime
from sqlalchemy import BigInteger, Boolean, DateTime, Float, Numeric, SmallInteger, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.storage.database import Base


class AnomalyEvent(Base):
    __tablename__ = "anomaly_events"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), index=True)
    market_id: Mapped[str | None] = mapped_column(String(66), index=True)
    anomaly_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    severity: Mapped[int] = mapped_column(SmallInteger, nullable=False, index=True)
    z_score: Mapped[float | None] = mapped_column(Numeric(8, 4))
    details_json: Mapped[dict | None] = mapped_column(JSONB)
    acknowledged: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)


class SignalEvent(Base):
    __tablename__ = "signal_events"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), index=True)
    strategy: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    market_id: Mapped[str | None] = mapped_column(String(66), index=True)
    direction: Mapped[str] = mapped_column(String(10), nullable=False)
    confidence: Mapped[float | None] = mapped_column(Numeric(5, 4))
    expected_edge: Mapped[float | None] = mapped_column(Numeric(8, 4))
    details_json: Mapped[dict | None] = mapped_column(JSONB)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending", index=True)
