from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.middleware import get_current_user_id
from app.dependencies import get_db
from app.models.event import AnomalyEvent
from pydantic import BaseModel

router = APIRouter(prefix="/anomalies", tags=["anomalies"])


class AnomalyOut(BaseModel):
    id: int
    time: datetime
    market_id: str | None
    anomaly_type: str
    severity: int
    z_score: float | None
    details_json: dict | None
    acknowledged: bool

    model_config = {"from_attributes": True}


@router.get("", response_model=list[AnomalyOut])
async def list_anomalies(
    severity_min: int = Query(1, ge=1, le=5),
    anomaly_type: str | None = Query(None),
    from_dt: datetime | None = Query(None, alias="from"),
    limit: int = Query(100, le=500),
    db: AsyncSession = Depends(get_db),
    _user_id: UUID = Depends(get_current_user_id),
):
    stmt = (
        select(AnomalyEvent)
        .where(AnomalyEvent.severity >= severity_min)
        .order_by(AnomalyEvent.time.desc())
        .limit(limit)
    )
    if anomaly_type:
        stmt = stmt.where(AnomalyEvent.anomaly_type == anomaly_type)
    if from_dt:
        stmt = stmt.where(AnomalyEvent.time >= from_dt)

    result = await db.execute(stmt)
    return result.scalars().all()


@router.post("/{anomaly_id}/acknowledge", status_code=204)
async def acknowledge_anomaly(
    anomaly_id: int,
    db: AsyncSession = Depends(get_db),
    _user_id: UUID = Depends(get_current_user_id),
):
    await db.execute(
        update(AnomalyEvent)
        .where(AnomalyEvent.id == anomaly_id)
        .values(acknowledged=True)
    )
    await db.commit()
