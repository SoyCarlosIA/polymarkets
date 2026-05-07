import uuid
from datetime import datetime
from sqlalchemy import Boolean, DateTime, String, Text, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.storage.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    tier: Mapped[str] = mapped_column(String(20), nullable=False, default="free")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    credentials: Mapped["UserCredentials | None"] = relationship(back_populates="user", uselist=False)
    followed_wallets: Mapped[list["UserFollowedWallet"]] = relationship(back_populates="user")
    copy_trading_config: Mapped["CopyTradingConfig | None"] = relationship(back_populates="user", uselist=False)  # type: ignore[name-defined]


class UserCredentials(Base):
    __tablename__ = "user_credentials"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    polygon_private_key_enc: Mapped[str | None] = mapped_column(Text)
    clob_api_key_enc: Mapped[str | None] = mapped_column(Text)
    clob_secret_enc: Mapped[str | None] = mapped_column(Text)
    clob_passphrase_enc: Mapped[str | None] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="credentials")


class UserFollowedWallet(Base):
    __tablename__ = "user_followed_wallets"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    wallet_addr: Mapped[str] = mapped_column(String(42), ForeignKey("wallets.address"), primary_key=True)
    followed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="followed_wallets")
