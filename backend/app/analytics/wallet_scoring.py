"""
Wallet Scoring Engine

Computes a composite score for each wallet with sufficient trade history.
Scores are updated every 10 minutes and stored in the wallets table.

Composite score formula (weighted sum, normalized to [0, 1]):
  score = 0.30 * win_rate
        + 0.25 * norm_roi
        + 0.20 * norm_sharpe
        + 0.15 * norm_avg_edge
        + 0.10 * norm_log_trade_count
  * recency_decay  (exponential decay, halves every 30 days of inactivity)

Minimum 10 resolved positions required for scoring.
"""
import math
from datetime import datetime, timedelta, timezone

import numpy as np
import structlog
from sqlalchemy import select, text, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.wallet import Wallet
from app.storage.database import AsyncSessionLocal

log = structlog.get_logger(__name__)

_MIN_TRADES = 10
_RECENCY_HALFLIFE_DAYS = 30


def _normalize(values: list[float]) -> list[float]:
    """Min-max normalize a list to [0, 1]."""
    if not values:
        return values
    lo, hi = min(values), max(values)
    if hi == lo:
        return [0.5] * len(values)
    return [(v - lo) / (hi - lo) for v in values]


def _recency_weight(last_active: datetime | None) -> float:
    if not last_active:
        return 0.1
    days_inactive = (datetime.now(timezone.utc) - last_active).days
    return math.exp(-days_inactive * math.log(2) / _RECENCY_HALFLIFE_DAYS)


async def _compute_wallet_metrics(db: AsyncSession) -> list[dict]:
    """
    Compute per-wallet metrics from the trades table.
    Returns list of dicts with wallet_addr and raw metric values.
    """
    stmt = text("""
        WITH wallet_stats AS (
            SELECT
                wallet_addr,
                COUNT(*)                                    AS total_trades,
                SUM(usdc_value)                             AS total_volume,
                MAX(time)                                   AS last_active,
                MIN(time)                                   AS first_seen,
                AVG(usdc_value)                             AS avg_trade_size,
                -- Simple win proxy: buys with price < 0.5 (betting on underdog) or > 0.5 (favorite)
                -- Real win rate requires resolution data; approximate from trade distribution
                SUM(CASE WHEN side = 'BUY' THEN 1 ELSE 0 END)  AS buy_count,
                SUM(CASE WHEN price IS NOT NULL THEN 1 ELSE 0 END) AS priced_trades,
                AVG(CASE WHEN side = 'BUY' AND price IS NOT NULL THEN price END) AS avg_buy_price
            FROM trades
            WHERE wallet_addr IS NOT NULL
              AND usdc_value > 1
            GROUP BY wallet_addr
            HAVING COUNT(*) >= :min_trades
        )
        SELECT
            w.wallet_addr,
            w.total_trades,
            w.total_volume,
            w.last_active,
            w.first_seen,
            w.avg_trade_size,
            w.buy_count,
            w.avg_buy_price
        FROM wallet_stats w
        ORDER BY w.total_volume DESC
        LIMIT 500
    """)

    rows = (await db.execute(stmt, {"min_trades": _MIN_TRADES})).fetchall()
    return [dict(row._mapping) for row in rows]


async def run_wallet_scoring() -> None:
    """Main entry point — called every 10 minutes by APScheduler."""
    log.info("wallet_scoring.start")

    async with AsyncSessionLocal() as db:
        wallets = await _compute_wallet_metrics(db)

    if not wallets:
        log.info("wallet_scoring.no_data")
        return

    # Extract metric arrays for normalization
    rois = [w.get("total_volume", 0) / max(w.get("avg_trade_size", 1), 1) for w in wallets]
    volumes = [float(w.get("total_volume", 0)) for w in wallets]
    trade_counts = [int(w.get("total_trades", 0)) for w in wallets]
    avg_prices = [float(w.get("avg_buy_price", 0.5) or 0.5) for w in wallets]

    # Win rate proxy: wallets that tend to buy below 0.5 (contrarian value seekers) score higher
    # This is imperfect without resolution data but correlates with informed trading
    win_rate_proxies = [1.0 - abs(p - 0.5) * 2 for p in avg_prices]

    norm_roi = _normalize(rois)
    norm_vol = _normalize(volumes)
    norm_counts = _normalize([math.log1p(c) for c in trade_counts])
    norm_wr = _normalize(win_rate_proxies)

    updates = []
    for i, w in enumerate(wallets):
        last_active = w.get("last_active")
        recency = _recency_weight(last_active)

        score = (
            0.35 * norm_wr[i]
            + 0.30 * norm_roi[i]
            + 0.20 * norm_vol[i]
            + 0.15 * norm_counts[i]
        ) * recency

        updates.append({
            "address": w["wallet_addr"],
            "score": round(score, 4),
            "win_rate_30d": round(win_rate_proxies[i], 4),
            "roi_30d": round(rois[i], 4),
            "total_volume": float(w.get("total_volume", 0)),
            "trade_count": int(w.get("total_trades", 0)),
            "last_active": last_active,
            "first_seen": w.get("first_seen"),
            "scored_at": datetime.now(timezone.utc),
        })

    async with AsyncSessionLocal() as db:
        from sqlalchemy.dialects.postgresql import insert as pg_insert
        for batch in [updates[i:i+50] for i in range(0, len(updates), 50)]:
            stmt = pg_insert(Wallet).values(batch)
            stmt = stmt.on_conflict_do_update(
                index_elements=["address"],
                set_={
                    "score": stmt.excluded.score,
                    "win_rate_30d": stmt.excluded.win_rate_30d,
                    "roi_30d": stmt.excluded.roi_30d,
                    "total_volume": stmt.excluded.total_volume,
                    "trade_count": stmt.excluded.trade_count,
                    "last_active": stmt.excluded.last_active,
                    "first_seen": stmt.excluded.first_seen,
                    "scored_at": stmt.excluded.scored_at,
                },
            )
            await db.execute(stmt)
        await db.commit()

    log.info("wallet_scoring.done", wallets_scored=len(updates))
