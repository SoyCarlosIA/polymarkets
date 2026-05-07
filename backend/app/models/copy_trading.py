import uuid
from datetime import datetime
from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.storage.database import Base


class CopyTradingConfig(Base):
    __tablename__ = "copy_trading_config"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    automation_mode: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    max_position_size: Mapped[float] = mapped_column(Numeric(18, 6), nullable=False, default=100.0)
    slippage_guard_pct: Mapped[float] = mapped_column(Numeric(5, 4), nullable=False, default=0.02)
    auto_execute_delay_seconds: Mapped[int] = mapped_column(nullable=False, default=5)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="copy_trading_config")  # type: ignore[name-defined]


class CopyTradeExecution(Base):
    __tablename__ = "copy_trade_executions"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    time: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
    source_wallet: Mapped[str | None] = mapped_column(String(42))
    hil_item_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("hil_queue_items.id")
    )
    market_id: Mapped[str | None] = mapped_column(String(66))
    side: Mapped[str | None] = mapped_column(String(4))
    size: Mapped[float | None] = mapped_column(Numeric(18, 6))
    fill_price: Mapped[float | None] = mapped_column(Numeric(6, 4))
    tx_hash: Mapped[str | None] = mapped_column(String(66))
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="submitted", index=True)
