"""
Order Book Imbalance Detector — Strategy 2

Computes imbalance = (bid_vol - ask_vol) / total_vol within 3% of mid.
Tracks a 60-period EWMA of imbalance history. A significant deviation from
the EWMA baseline (> 0.40) indicates one side of the book is being systematically swept.

This is a structural tell: smart money quietly accumulating before a price move.
"""
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass

import numpy as np
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


@dataclass
class OBImbalanceResult:
    market_id: str
    imbalance: float
    ewma_baseline: float
    deviation: float
    severity: int
    direction: str  # "BID_HEAVY" | "ASK_HEAVY"


async def detect_ob_imbalance(db: AsyncSession) -> list[OBImbalanceResult]:
    """
    For every market with recent orderbook snapshots:
    1. Fetch last 60 snapshots to compute EWMA baseline
    2. Compare latest imbalance_ratio to EWMA
    3. Deviation > 0.40 → signal
    """
    now = datetime.now(timezone.utc)
    window_start = now - timedelta(hours=2)

    stmt = text("""
        SELECT market_id, time, imbalance_ratio
        FROM orderbook_snapshots
        WHERE time >= :window_start AND imbalance_ratio IS NOT NULL
        ORDER BY market_id, time ASC
    """)
    rows = await db.execute(stmt, {"window_start": window_start})
    data = rows.fetchall()

    if not data:
        return []

    from collections import defaultdict
    by_market: dict[str, list[float]] = defaultdict(list)
    for row in data:
        by_market[row.market_id].append(float(row.imbalance_ratio))

    results = []
    for market_id, imbalances in by_market.items():
        if len(imbalances) < 5:
            continue

        arr = np.array(imbalances)

        # Compute EWMA with span=min(60, len)
        span = min(60, len(arr))
        alpha = 2.0 / (span + 1)
        ewma = arr[0]
        for v in arr[1:]:
            ewma = alpha * v + (1 - alpha) * ewma

        current = arr[-1]
        deviation = abs(current - ewma)

        if deviation < 0.40:
            continue

        severity = 3
        if deviation >= 0.70:
            severity = 5
        elif deviation >= 0.55:
            severity = 4

        direction = "BID_HEAVY" if current > ewma else "ASK_HEAVY"

        results.append(OBImbalanceResult(
            market_id=market_id,
            imbalance=float(current),
            ewma_baseline=float(ewma),
            deviation=float(deviation),
            severity=severity,
            direction=direction,
        ))

    return results
