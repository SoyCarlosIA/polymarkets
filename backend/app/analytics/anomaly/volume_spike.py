"""
Volume Spike Detector — Strategy 1

Computes a rolling Z-score of the current 1-minute volume against the 24h baseline
for each active market. A high Z-score before any price move is a key insider signal.

Z > 2.5 → severity 3, Z > 3.5 → severity 4, Z > 5.0 → severity 5.
"""
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass

import numpy as np
from sqlalchemy import select, func, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.timeseries import VolumeTick


@dataclass
class VolumeSpikeResult:
    market_id: str
    z_score: float
    severity: int
    current_volume: float
    baseline_mean: float
    baseline_std: float


async def detect_volume_spikes(db: AsyncSession) -> list[VolumeSpikeResult]:
    """
    For every market with recent volume data, compute:
      z = (current_1m_volume - 24h_mean) / 24h_std
    Returns markets with z > 2.5.
    """
    now = datetime.now(timezone.utc)
    window_start = now - timedelta(hours=24)
    current_window = now - timedelta(minutes=2)

    # Fetch all volume ticks from the last 24h using TimescaleDB time_bucket
    stmt = text("""
        SELECT
            market_id,
            time_bucket('1 minute', time) AS bucket,
            SUM(volume_1m) AS vol
        FROM volume_ticks
        WHERE time >= :window_start
        GROUP BY market_id, bucket
        ORDER BY market_id, bucket
    """)
    rows = await db.execute(stmt, {"window_start": window_start})
    data = rows.fetchall()

    if not data:
        return []

    # Group by market
    from collections import defaultdict
    by_market: dict[str, list[tuple]] = defaultdict(list)
    for row in data:
        by_market[row.market_id].append((row.bucket, float(row.vol or 0)))

    results = []
    for market_id, buckets in by_market.items():
        if len(buckets) < 10:  # need enough history for meaningful stats
            continue

        volumes = np.array([v for _, v in buckets])
        # Most recent bucket is "current"
        current_vol = volumes[-1]
        baseline = volumes[:-1]

        if len(baseline) < 5:
            continue

        mean = np.mean(baseline)
        std = np.std(baseline)

        if std < 1e-6:  # flat market, no meaningful std
            continue

        z = (current_vol - mean) / std

        if z < 2.5:
            continue

        severity = 3
        if z >= 5.0:
            severity = 5
        elif z >= 3.5:
            severity = 4

        results.append(VolumeSpikeResult(
            market_id=market_id,
            z_score=float(z),
            severity=severity,
            current_volume=float(current_vol),
            baseline_mean=float(mean),
            baseline_std=float(std),
        ))

    return results
