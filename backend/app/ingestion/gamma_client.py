"""Polls the Polymarket Gamma API for market metadata and upserts into the markets table."""
import asyncio
from datetime import datetime
from typing import Any

import httpx
import structlog
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.market import Market
from app.storage.database import AsyncSessionLocal

log = structlog.get_logger(__name__)
_settings = get_settings()

_MARKETS_ENDPOINT = f"{_settings.gamma_api_url}/markets"
_PAGE_LIMIT = 100


async def _fetch_markets_page(client: httpx.AsyncClient, offset: int) -> list[dict]:
    resp = await client.get(
        _MARKETS_ENDPOINT,
        params={"limit": _PAGE_LIMIT, "offset": offset, "active": "true"},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


async def _upsert_markets(markets: list[dict]) -> None:
    if not markets:
        return

    rows = []
    for m in markets:
        rows.append({
            "id": m.get("conditionId") or m.get("id", ""),
            "question": m.get("question"),
            "category": m.get("category") or (m.get("tags", [None])[0] if m.get("tags") else None),
            "resolution_dt": m.get("endDate") or m.get("resolutionTime"),
            "status": "active" if m.get("active") else "closed",
            "outcomes_json": m.get("outcomes") or m.get("tokens"),
            "metadata_json": {k: v for k, v in m.items() if k not in {"question", "category", "endDate", "outcomes", "tokens", "active"}},
            "updated_at": datetime.utcnow(),
        })

    async with AsyncSessionLocal() as db:
        stmt = pg_insert(Market).values(rows)
        stmt = stmt.on_conflict_do_update(
            index_elements=["id"],
            set_={
                "question": stmt.excluded.question,
                "category": stmt.excluded.category,
                "resolution_dt": stmt.excluded.resolution_dt,
                "status": stmt.excluded.status,
                "outcomes_json": stmt.excluded.outcomes_json,
                "metadata_json": stmt.excluded.metadata_json,
                "updated_at": stmt.excluded.updated_at,
            },
        )
        await db.execute(stmt)
        await db.commit()


async def poll_markets() -> None:
    """Fetch all active markets and upsert. Called by APScheduler every 60s."""
    log.info("gamma.poll_start")
    async with httpx.AsyncClient() as client:
        offset = 0
        total = 0
        while True:
            try:
                page = await _fetch_markets_page(client, offset)
            except Exception as exc:
                log.error("gamma.fetch_error", error=str(exc))
                break
            if not page:
                break
            await _upsert_markets(page)
            total += len(page)
            if len(page) < _PAGE_LIMIT:
                break
            offset += _PAGE_LIMIT

    log.info("gamma.poll_done", total=total)
