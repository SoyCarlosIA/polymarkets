"""
Writes price ticks, volume ticks, and orderbook snapshots to TimescaleDB.
Called by the polling loop and the WebSocket message handler.
"""
from datetime import datetime, timezone
from collections import defaultdict

import structlog
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.models.timeseries import PriceTick, VolumeTick, OrderBookSnapshot
from app.storage.database import AsyncSessionLocal

log = structlog.get_logger(__name__)

# In-memory rolling 1-min volume accumulator: market_id → [usdc_value, ...]
_volume_buffer: dict[str, list[float]] = defaultdict(list)


async def write_price_tick(
    market_id: str,
    outcome_index: int,
    price: float,
    best_bid: float | None = None,
    best_ask: float | None = None,
) -> None:
    spread = (best_ask - best_bid) if best_bid and best_ask else None
    row = {
        "time": datetime.now(timezone.utc),
        "market_id": market_id,
        "outcome_index": outcome_index,
        "price": price,
        "best_bid": best_bid,
        "best_ask": best_ask,
        "spread": spread,
    }
    async with AsyncSessionLocal() as db:
        stmt = pg_insert(PriceTick).values([row]).on_conflict_do_nothing()
        await db.execute(stmt)
        await db.commit()


async def write_orderbook_snapshot(
    market_id: str,
    bids: list[dict],
    asks: list[dict],
    imbalance: float | None,
) -> None:
    row = {
        "time": datetime.now(timezone.utc),
        "market_id": market_id,
        "bid_depth_json": bids[:10],
        "ask_depth_json": asks[:10],
        "imbalance_ratio": imbalance,
    }
    async with AsyncSessionLocal() as db:
        stmt = pg_insert(OrderBookSnapshot).values([row]).on_conflict_do_nothing()
        await db.execute(stmt)
        await db.commit()


def accumulate_volume(market_id: str, usdc_value: float) -> None:
    """Buffer trade volume; flush every minute via flush_volume_ticks."""
    _volume_buffer[market_id].append(usdc_value)


async def flush_volume_ticks() -> None:
    """Write accumulated volume to volume_ticks. Called every minute by scheduler."""
    if not _volume_buffer:
        return

    rows = []
    now = datetime.now(timezone.utc)
    for market_id, values in list(_volume_buffer.items()):
        vol = sum(values)
        rows.append({
            "time": now,
            "market_id": market_id,
            "volume_1m": vol,
            "volume_5m": None,
            "trade_count": len(values),
        })
        _volume_buffer[market_id].clear()

    if not rows:
        return

    async with AsyncSessionLocal() as db:
        stmt = pg_insert(VolumeTick).values(rows).on_conflict_do_nothing()
        await db.execute(stmt)
        await db.commit()
    log.debug("tick_writer.volume_flush", markets=len(rows))
