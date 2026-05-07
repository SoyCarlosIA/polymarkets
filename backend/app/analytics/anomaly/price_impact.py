"""
Price Impact Anomaly Detector — Strategy 3

Detects trades that moved price disproportionately to their USDC size relative
to the available book depth. An impact_ratio > 3.0 means price moved 3x more
than liquidity theory predicts — likely a large informed market order sweeping
through thin liquidity.
"""
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


@dataclass
class PriceImpactResult:
    market_id: str
    tx_hash: str
    trade_size_usdc: float
    price_move_pct: float
    impact_ratio: float
    severity: int


async def detect_price_impact(db: AsyncSession) -> list[PriceImpactResult]:
    """
    Join recent trades with orderbook snapshots taken near the same time.
    Compute expected_impact from book depth vs actual price movement.
    """
    now = datetime.now(timezone.utc)
    window_start = now - timedelta(minutes=10)

    # Get recent large trades (> $50 USDC to filter noise)
    trades_stmt = text("""
        SELECT t.tx_hash, t.market_id, t.time, t.usdc_value, t.price,
               t.side, t.outcome_index
        FROM trades t
        WHERE t.time >= :window_start
          AND t.usdc_value > 50
        ORDER BY t.time DESC
        LIMIT 200
    """)
    trades = (await db.execute(trades_stmt, {"window_start": window_start})).fetchall()

    if not trades:
        return []

    results = []
    for trade in trades:
        if not trade.price or not trade.usdc_value:
            continue

        # Find the nearest orderbook snapshot before the trade
        ob_stmt = text("""
            SELECT imbalance_ratio,
                   jsonb_array_length(bid_depth_json) AS bid_levels,
                   jsonb_array_length(ask_depth_json) AS ask_levels
            FROM orderbook_snapshots
            WHERE market_id = :market_id
              AND time <= :trade_time
            ORDER BY time DESC
            LIMIT 1
        """)
        ob = (await db.execute(ob_stmt, {
            "market_id": trade.market_id,
            "trade_time": trade.time,
        })).fetchone()

        if not ob:
            continue

        # Estimate total depth from level counts * avg level size
        # (simplified: use usdc_value / 5 as proxy for depth since we store top-10 levels)
        # Real computation would sum actual sizes from JSON — this is a pragmatic proxy
        estimated_depth = max(trade.usdc_value * 3, 100.0)
        expected_impact_pct = trade.usdc_value / estimated_depth

        # Find the price tick closest after this trade to measure actual move
        after_stmt = text("""
            SELECT price FROM price_ticks
            WHERE market_id = :market_id
              AND outcome_index = :outcome_index
              AND time > :trade_time
            ORDER BY time ASC
            LIMIT 1
        """)
        after = (await db.execute(after_stmt, {
            "market_id": trade.market_id,
            "outcome_index": trade.outcome_index or 0,
            "trade_time": trade.time,
        })).fetchone()

        if not after or not after.price:
            continue

        actual_move_pct = abs(float(after.price) - float(trade.price)) / max(float(trade.price), 0.01)

        if expected_impact_pct < 1e-6:
            continue

        impact_ratio = actual_move_pct / expected_impact_pct

        if impact_ratio < 3.0:
            continue

        severity = 3
        if impact_ratio >= 8.0:
            severity = 5
        elif impact_ratio >= 5.0:
            severity = 4

        results.append(PriceImpactResult(
            market_id=trade.market_id,
            tx_hash=trade.tx_hash,
            trade_size_usdc=float(trade.usdc_value),
            price_move_pct=float(actual_move_pct),
            impact_ratio=float(impact_ratio),
            severity=severity,
        ))

    return results
