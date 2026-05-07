import uuid
from datetime import datetime
from sqlalchemy import BigInteger, DateTime, ForeignKey, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.storage.database import Base


class HILQueueItem(Base):
    __tablename__ = "hil_queue_items"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    signal_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("signal_events.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="waiting", index=True)
    user_notes: Mapped[str | None] = mapped_column(Text)
    actioned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    market_id: Mapped[str | None] = mapped_column(String(66))
    outcome_index: Mapped[int | None] = mapped_column()
    side: Mapped[str | None] = mapped_column(String(4))
    recommended_size: Mapped[float | None] = mapped_column(Numeric(18, 6))
    recommended_price: Mapped[float | None] = mapped_column(Numeric(6, 4))
    actual_size: Mapped[float | None] = mapped_column(Numeric(18, 6))
    actual_price: Mapped[float | None] = mapped_column(Numeric(6, 4))

    strategy: Mapped[str | None] = mapped_column(String(50))
    confidence: Mapped[float | None] = mapped_column(Numeric(5, 4))
    expected_edge: Mapped[float | None] = mapped_column(Numeric(8, 4))
