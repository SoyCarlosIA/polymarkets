from datetime import datetime
from typing import Annotated
from uuid import UUID

import httpx
import structlog
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.middleware import get_current_user_id
from app.dependencies import get_db
from app.ingestion.clob_client import get_orderbook, parse_orderbook
from app.models.market import Market
from app.models.timeseries import PriceTick
from app.schemas.market import MarketListOut, MarketOut, OrderBookOut, PricePointOut
from app.config import get_settings

router = APIRouter(prefix="/markets", tags=["markets"])
log = structlog.get_logger(__name__)
_settings = get_settings()


@router.get("", response_model=MarketListOut)
async def list_markets(
    status: str | None = Query(None),
    category: str | None = Query(None),
    q: str | None = Query(None, description="Search question text"),
    limit: int = Query(50, le=200),
    offset: int = Query(0),
    db: AsyncSession = Depends(get_db),
    _user_id: UUID = Depends(get_current_user_id),
):
    stmt = select(Market)
    if status:
        stmt = stmt.where(Market.status == status)
    if category:
        stmt = stmt.where(Market.category == category)
    if q:
        stmt = stmt.where(Market.question.ilike(f"%{q}%"))

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = await db.scalar(count_stmt) or 0

    stmt = stmt.order_by(Market.updated_at.desc()).offset(offset).limit(limit)
    result = await db.execute(stmt)
    items = result.scalars().all()
    return MarketListOut(items=items, total=total)


@router.get("/{market_id}", response_model=MarketOut)
async def get_market(
    market_id: str,
    db: AsyncSession = Depends(get_db),
    _user_id: UUID = Depends(get_current_user_id),
):
    market = await db.get(Market, market_id)
    if not market:
        raise HTTPException(status_code=404, detail="Market not found")
    return market


@router.get("/{market_id}/orderbook", response_model=OrderBookOut)
async def get_market_orderbook(
    market_id: str,
    db: AsyncSession = Depends(get_db),
    _user_id: UUID = Depends(get_current_user_id),
):
    market = await db.get(Market, market_id)
    if not market:
        raise HTTPException(status_code=404, detail="Market not found")

    # Get first outcome token id
    token_id = market_id  # fallback — real token ID is in outcomes_json
    if market.outcomes_json:
        outcomes = market.outcomes_json
        if isinstance(outcomes, list) and outcomes:
            token_id = outcomes[0].get("token_id") or outcomes[0].get("id") or market_id

    async with httpx.AsyncClient() as client:
        raw = await get_orderbook(token_id, client)

    if not raw:
        raise HTTPException(status_code=503, detail="Order book unavailable")

    parsed = parse_orderbook(raw)
    return OrderBookOut(
        market_id=market_id,
        bids=parsed["bids"],
        asks=parsed["asks"],
        mid=parsed["mid"],
        imbalance=parsed["imbalance"],
        timestamp=datetime.utcnow(),
    )


@router.get("/{market_id}/price-history", response_model=list[PricePointOut])
async def get_price_history(
    market_id: str,
    interval: str = Query("1m", description="1m | 5m | 1h"),
    from_dt: datetime | None = Query(None, alias="from"),
    db: AsyncSession = Depends(get_db),
    _user_id: UUID = Depends(get_current_user_id),
):
    stmt = (
        select(PriceTick)
        .where(PriceTick.market_id == market_id)
        .order_by(PriceTick.time.desc())
        .limit(500)
    )
    if from_dt:
        stmt = stmt.where(PriceTick.time >= from_dt)

    result = await db.execute(stmt)
    ticks = result.scalars().all()
    return [
        PricePointOut(time=t.time, price=float(t.price or 0), best_bid=float(t.best_bid) if t.best_bid else None, best_ask=float(t.best_ask) if t.best_ask else None)
        for t in ticks
    ]
