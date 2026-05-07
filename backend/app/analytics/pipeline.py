"""
Master analytics pipeline — runs all anomaly detectors every 30s,
persists AnomalyEvent rows, and broadcasts via Redis pub/sub to frontend.
"""
from datetime import datetime, timezone

import orjson
import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.analytics.anomaly.volume_spike import detect_volume_spikes
from app.analytics.anomaly.orderbook_imbalance import detect_ob_imbalance
from app.analytics.anomaly.price_impact import detect_price_impact
from app.models.event import AnomalyEvent
from app.storage.database import AsyncSessionLocal
from app.storage.redis_client import get_redis

log = structlog.get_logger(__name__)

# Deduplication: track recently fired anomalies to avoid repeat blasts
# key: (market_id, anomaly_type) → last_fired timestamp
_dedup_cache: dict[tuple, datetime] = {}
_DEDUP_WINDOW_SECONDS = 120  # don't re-fire same anomaly within 2 minutes


def _should_fire(market_id: str, anomaly_type: str) -> bool:
    key = (market_id, anomaly_type)
    last = _dedup_cache.get(key)
    now = datetime.now(timezone.utc)
    if last and (now - last).seconds < _DEDUP_WINDOW_SECONDS:
        return False
    _dedup_cache[key] = now
    return True


async def _save_and_broadcast(events: list[dict]) -> None:
    if not events:
        return

    redis = get_redis()
    async with AsyncSessionLocal() as db:
        for e in events:
            row = AnomalyEvent(
                time=e["time"],
                market_id=e["market_id"],
                anomaly_type=e["anomaly_type"],
                severity=e["severity"],
                z_score=e.get("z_score"),
                details_json=e.get("details"),
            )
            db.add(row)
            await db.flush()

            msg = {
                "type": "anomaly",
                "id": row.id,
                "anomaly_type": e["anomaly_type"],
                "market_id": e["market_id"],
                "severity": e["severity"],
                "z_score": e.get("z_score"),
                "details": e.get("details"),
                "ts": e["time"].isoformat(),
            }
            await redis.publish("analytics:events", orjson.dumps(msg).decode())

        await db.commit()
    await redis.aclose()


async def run_analytics_pipeline() -> None:
    """Called every 30s by APScheduler."""
    async with AsyncSessionLocal() as db:
        events: list[dict] = []
        now = datetime.now(timezone.utc)

        # --- Volume Spike ---
        try:
            spikes = await detect_volume_spikes(db)
            for s in spikes:
                if _should_fire(s.market_id, "VOLUME_SPIKE"):
                    events.append({
                        "time": now,
                        "market_id": s.market_id,
                        "anomaly_type": "VOLUME_SPIKE",
                        "severity": s.severity,
                        "z_score": s.z_score,
                        "details": {
                            "current_volume": s.current_volume,
                            "baseline_mean": s.baseline_mean,
                            "baseline_std": s.baseline_std,
                        },
                    })
        except Exception as exc:
            log.error("pipeline.volume_spike_error", error=str(exc))

        # --- Order Book Imbalance ---
        try:
            imbalances = await detect_ob_imbalance(db)
            for i in imbalances:
                if _should_fire(i.market_id, "OB_IMBALANCE"):
                    events.append({
                        "time": now,
                        "market_id": i.market_id,
                        "anomaly_type": "OB_IMBALANCE",
                        "severity": i.severity,
                        "z_score": i.deviation,
                        "details": {
                            "imbalance": i.imbalance,
                            "ewma_baseline": i.ewma_baseline,
                            "deviation": i.deviation,
                            "direction": i.direction,
                        },
                    })
        except Exception as exc:
            log.error("pipeline.ob_imbalance_error", error=str(exc))

        # --- Price Impact ---
        try:
            impacts = await detect_price_impact(db)
            for p in impacts:
                if _should_fire(p.market_id, "PRICE_IMPACT"):
                    events.append({
                        "time": now,
                        "market_id": p.market_id,
                        "anomaly_type": "PRICE_IMPACT",
                        "severity": p.severity,
                        "z_score": p.impact_ratio,
                        "details": {
                            "tx_hash": p.tx_hash,
                            "trade_size_usdc": p.trade_size_usdc,
                            "price_move_pct": p.price_move_pct,
                            "impact_ratio": p.impact_ratio,
                        },
                    })
        except Exception as exc:
            log.error("pipeline.price_impact_error", error=str(exc))

    if events:
        log.info("pipeline.events_fired", count=len(events))
        await _save_and_broadcast(events)
