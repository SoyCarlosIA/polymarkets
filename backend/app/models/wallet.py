from datetime import datetime
from sqlalchemy import DateTime, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.storage.database import Base


class Wallet(Base):
    __tablename__ = "wallets"

    address: Mapped[str] = mapped_column(String(42), primary_key=True)
    display_name: Mapped[str | None] = mapped_column(String(100))
    first_seen: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_active: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    win_rate_30d: Mapped[float | None] = mapped_column(Numeric(5, 4))
    roi_30d: Mapped[float | None] = mapped_column(Numeric(10, 4))
    sharpe_30d: Mapped[float | None] = mapped_column(Numeric(8, 4))
    kelly_edge: Mapped[float | None] = mapped_column(Numeric(8, 4))
    total_volume: Mapped[float | None] = mapped_column(Numeric(18, 6))
    trade_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    score: Mapped[float | None] = mapped_column(Numeric(8, 4), index=True)
    scored_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
