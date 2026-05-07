"""APScheduler-based polling orchestrator. All jobs share the FastAPI event loop."""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
import structlog

from app.ingestion.gamma_client import poll_markets

log = structlog.get_logger(__name__)

_scheduler: AsyncIOScheduler | None = None


def create_scheduler() -> AsyncIOScheduler:
    global _scheduler
    _scheduler = AsyncIOScheduler(timezone="UTC")

    _scheduler.add_job(
        poll_markets,
        trigger=IntervalTrigger(seconds=60),
        id="poll_markets",
        replace_existing=True,
        max_instances=1,
        misfire_grace_time=30,
    )

    # Volume tick flush every 60s
    from app.ingestion.tick_writer import flush_volume_ticks
    _scheduler.add_job(
        flush_volume_ticks,
        trigger=IntervalTrigger(seconds=60),
        id="flush_volume_ticks",
        replace_existing=True,
        max_instances=1,
    )

    # Graph wallet polling every 5 minutes
    from app.ingestion.graph_client import poll_top_traders
    _scheduler.add_job(
        poll_top_traders,
        trigger=IntervalTrigger(seconds=300),
        id="poll_top_traders",
        replace_existing=True,
        max_instances=1,
        misfire_grace_time=60,
    )

    # Analytics pipeline every 30 seconds (anomaly detection)
    from app.analytics.pipeline import run_analytics_pipeline
    _scheduler.add_job(
        run_analytics_pipeline,
        trigger=IntervalTrigger(seconds=30),
        id="analytics_pipeline",
        replace_existing=True,
        max_instances=1,
        misfire_grace_time=15,
    )

    # Wallet scoring every 10 minutes
    from app.analytics.wallet_scoring import run_wallet_scoring
    _scheduler.add_job(
        run_wallet_scoring,
        trigger=IntervalTrigger(seconds=600),
        id="wallet_scoring",
        replace_existing=True,
        max_instances=1,
        misfire_grace_time=120,
    )

    return _scheduler


def get_scheduler() -> AsyncIOScheduler:
    if _scheduler is None:
        raise RuntimeError("Scheduler not initialized")
    return _scheduler
