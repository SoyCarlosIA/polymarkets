"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-05-03
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable TimescaleDB extension
    op.execute("CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE")

    # ── Shared tables ──────────────────────────────────────────────────────────

    op.create_table(
        "markets",
        sa.Column("id", sa.String(66), primary_key=True),
        sa.Column("question", sa.Text),
        sa.Column("category", sa.String(100), index=True),
        sa.Column("resolution_dt", sa.DateTime(timezone=True)),
        sa.Column("status", sa.String(20), nullable=False, server_default="active"),
        sa.Column("outcomes_json", postgresql.JSONB),
        sa.Column("metadata_json", postgresql.JSONB),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_markets_status", "markets", ["status"])
    op.create_index("ix_markets_category", "markets", ["category"])

    op.create_table(
        "wallets",
        sa.Column("address", sa.String(42), primary_key=True),
        sa.Column("display_name", sa.String(100)),
        sa.Column("first_seen", sa.DateTime(timezone=True)),
        sa.Column("last_active", sa.DateTime(timezone=True)),
        sa.Column("win_rate_30d", sa.Numeric(5, 4)),
        sa.Column("roi_30d", sa.Numeric(10, 4)),
        sa.Column("sharpe_30d", sa.Numeric(8, 4)),
        sa.Column("kelly_edge", sa.Numeric(8, 4)),
        sa.Column("total_volume", sa.Numeric(18, 6)),
        sa.Column("trade_count", sa.Integer, nullable=False, server_default="0"),
        sa.Column("score", sa.Numeric(8, 4)),
        sa.Column("scored_at", sa.DateTime(timezone=True)),
    )
    op.create_index("ix_wallets_score", "wallets", ["score"])

    # ── Time-series hypertables ────────────────────────────────────────────────

    op.create_table(
        "price_ticks",
        sa.Column("time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("market_id", sa.String(66), nullable=False),
        sa.Column("outcome_index", sa.SmallInteger, nullable=False),
        sa.Column("price", sa.Numeric(6, 4)),
        sa.Column("best_bid", sa.Numeric(6, 4)),
        sa.Column("best_ask", sa.Numeric(6, 4)),
        sa.Column("spread", sa.Numeric(6, 4)),
        sa.PrimaryKeyConstraint("time", "market_id", "outcome_index"),
    )
    op.execute("SELECT create_hypertable('price_ticks', 'time', if_not_exists => TRUE)")
    op.execute("CREATE INDEX IF NOT EXISTS ix_price_ticks_market_time ON price_ticks (market_id, time DESC)")

    op.create_table(
        "volume_ticks",
        sa.Column("time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("market_id", sa.String(66), nullable=False),
        sa.Column("volume_1m", sa.Numeric(18, 6)),
        sa.Column("volume_5m", sa.Numeric(18, 6)),
        sa.Column("trade_count", sa.Integer, nullable=False, server_default="0"),
        sa.PrimaryKeyConstraint("time", "market_id"),
    )
    op.execute("SELECT create_hypertable('volume_ticks', 'time', if_not_exists => TRUE)")
    op.execute("CREATE INDEX IF NOT EXISTS ix_volume_ticks_market_time ON volume_ticks (market_id, time DESC)")

    op.create_table(
        "orderbook_snapshots",
        sa.Column("time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("market_id", sa.String(66), nullable=False),
        sa.Column("bid_depth_json", postgresql.JSONB),
        sa.Column("ask_depth_json", postgresql.JSONB),
        sa.Column("imbalance_ratio", sa.Numeric(8, 4)),
        sa.PrimaryKeyConstraint("time", "market_id"),
    )
    op.execute("SELECT create_hypertable('orderbook_snapshots', 'time', if_not_exists => TRUE)")
    op.execute("CREATE INDEX IF NOT EXISTS ix_ob_market_time ON orderbook_snapshots (market_id, time DESC)")

    op.create_table(
        "trades",
        sa.Column("tx_hash", sa.String(66), primary_key=True),
        sa.Column("time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("market_id", sa.String(66)),
        sa.Column("wallet_addr", sa.String(42)),
        sa.Column("side", sa.String(4)),
        sa.Column("outcome_index", sa.SmallInteger),
        sa.Column("price", sa.Numeric(6, 4)),
        sa.Column("size", sa.Numeric(18, 6)),
        sa.Column("usdc_value", sa.Numeric(18, 6)),
    )
    op.execute("SELECT create_hypertable('trades', 'time', migrate_data => TRUE, if_not_exists => TRUE)")
    op.execute("CREATE INDEX IF NOT EXISTS ix_trades_market_time ON trades (market_id, time DESC)")
    op.execute("CREATE INDEX IF NOT EXISTS ix_trades_wallet_time ON trades (wallet_addr, time DESC)")

    # ── Event tables ───────────────────────────────────────────────────────────

    op.create_table(
        "anomaly_events",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("time", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("market_id", sa.String(66)),
        sa.Column("anomaly_type", sa.String(50), nullable=False),
        sa.Column("severity", sa.SmallInteger, nullable=False),
        sa.Column("z_score", sa.Numeric(8, 4)),
        sa.Column("details_json", postgresql.JSONB),
        sa.Column("acknowledged", sa.Boolean, nullable=False, server_default="false"),
    )
    op.create_index("ix_anomaly_time", "anomaly_events", ["time"])
    op.create_index("ix_anomaly_severity", "anomaly_events", ["severity"])
    op.create_index("ix_anomaly_market", "anomaly_events", ["market_id"])

    op.create_table(
        "signal_events",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("time", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("strategy", sa.String(50), nullable=False),
        sa.Column("market_id", sa.String(66)),
        sa.Column("direction", sa.String(10), nullable=False),
        sa.Column("confidence", sa.Numeric(5, 4)),
        sa.Column("expected_edge", sa.Numeric(8, 4)),
        sa.Column("details_json", postgresql.JSONB),
        sa.Column("status", sa.String(20), nullable=False, server_default="pending"),
    )
    op.create_index("ix_signal_time", "signal_events", ["time"])
    op.create_index("ix_signal_status", "signal_events", ["status"])

    # ── Per-user tables ────────────────────────────────────────────────────────

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("tier", sa.String(20), nullable=False, server_default="free"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
    )
    op.create_index("ix_users_email", "users", ["email"])

    op.create_table(
        "user_credentials",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("polygon_private_key_enc", sa.Text),
        sa.Column("clob_api_key_enc", sa.Text),
        sa.Column("clob_secret_enc", sa.Text),
        sa.Column("clob_passphrase_enc", sa.Text),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "user_followed_wallets",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("wallet_addr", sa.String(42), sa.ForeignKey("wallets.address"), primary_key=True),
        sa.Column("followed_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "copy_trading_config",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("automation_mode", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("max_position_size", sa.Numeric(18, 6), nullable=False, server_default="100"),
        sa.Column("slippage_guard_pct", sa.Numeric(5, 4), nullable=False, server_default="0.02"),
        sa.Column("auto_execute_delay_seconds", sa.Integer, nullable=False, server_default="5"),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "hil_queue_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("signal_id", sa.BigInteger, sa.ForeignKey("signal_events.id")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("expires_at", sa.DateTime(timezone=True)),
        sa.Column("status", sa.String(20), nullable=False, server_default="waiting"),
        sa.Column("user_notes", sa.Text),
        sa.Column("actioned_at", sa.DateTime(timezone=True)),
        sa.Column("market_id", sa.String(66)),
        sa.Column("outcome_index", sa.SmallInteger),
        sa.Column("side", sa.String(4)),
        sa.Column("recommended_size", sa.Numeric(18, 6)),
        sa.Column("recommended_price", sa.Numeric(6, 4)),
        sa.Column("actual_size", sa.Numeric(18, 6)),
        sa.Column("actual_price", sa.Numeric(6, 4)),
        sa.Column("strategy", sa.String(50)),
        sa.Column("confidence", sa.Numeric(5, 4)),
        sa.Column("expected_edge", sa.Numeric(8, 4)),
    )
    op.create_index("ix_hil_user_status", "hil_queue_items", ["user_id", "status"])

    op.create_table(
        "copy_trade_executions",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("time", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("source_wallet", sa.String(42)),
        sa.Column("hil_item_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("hil_queue_items.id")),
        sa.Column("market_id", sa.String(66)),
        sa.Column("side", sa.String(4)),
        sa.Column("size", sa.Numeric(18, 6)),
        sa.Column("fill_price", sa.Numeric(6, 4)),
        sa.Column("tx_hash", sa.String(66)),
        sa.Column("status", sa.String(20), nullable=False, server_default="submitted"),
    )
    op.create_index("ix_executions_user_time", "copy_trade_executions", ["user_id", "time"])


def downgrade() -> None:
    op.drop_table("copy_trade_executions")
    op.drop_table("hil_queue_items")
    op.drop_table("copy_trading_config")
    op.drop_table("user_followed_wallets")
    op.drop_table("user_credentials")
    op.drop_table("users")
    op.drop_table("signal_events")
    op.drop_table("anomaly_events")
    op.drop_table("trades")
    op.drop_table("orderbook_snapshots")
    op.drop_table("volume_ticks")
    op.drop_table("price_ticks")
    op.drop_table("wallets")
    op.drop_table("markets")
