from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.middleware import get_current_user_id
from app.dependencies import get_db
from app.models.user import UserFollowedWallet
from app.models.wallet import Wallet
from app.schemas.wallet import WalletLeaderboardOut, WalletOut, WalletPositionOut

router = APIRouter(prefix="/wallets", tags=["wallets"])


async def _is_followed(db: AsyncSession, user_id: UUID, wallet_addr: str) -> bool:
    row = await db.scalar(
        select(UserFollowedWallet).where(
            UserFollowedWallet.user_id == user_id,
            UserFollowedWallet.wallet_addr == wallet_addr,
        )
    )
    return row is not None


@router.get("/leaderboard", response_model=WalletLeaderboardOut)
async def leaderboard(
    sort_by: str = Query("score", pattern="^(score|roi_30d|win_rate_30d|total_volume|trade_count)$"),
    limit: int = Query(50, le=200),
    offset: int = Query(0),
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_current_user_id),
):
    sort_col = getattr(Wallet, sort_by)
    stmt = (
        select(Wallet)
        .where(Wallet.score.is_not(None))
        .order_by(sort_col.desc().nulls_last())
        .offset(offset)
        .limit(limit)
    )
    total = await db.scalar(
        select(func.count()).select_from(select(Wallet).where(Wallet.score.is_not(None)).subquery())
    ) or 0

    result = await db.execute(stmt)
    wallets = result.scalars().all()

    # Annotate with is_followed
    followed = set()
    if wallets:
        rows = await db.execute(
            select(UserFollowedWallet.wallet_addr).where(
                UserFollowedWallet.user_id == user_id,
                UserFollowedWallet.wallet_addr.in_([w.address for w in wallets]),
            )
        )
        followed = {r[0] for r in rows.fetchall()}

    items = []
    for w in wallets:
        out = WalletOut.model_validate(w)
        out.is_followed = w.address in followed
        items.append(out)

    return WalletLeaderboardOut(items=items, total=total)


@router.get("/{address}", response_model=WalletOut)
async def get_wallet(
    address: str,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_current_user_id),
):
    wallet = await db.get(Wallet, address.lower())
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")
    out = WalletOut.model_validate(wallet)
    out.is_followed = await _is_followed(db, user_id, address.lower())
    return out


@router.post("/{address}/follow", status_code=201)
async def follow_wallet(
    address: str,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_current_user_id),
):
    # Ensure wallet row exists
    wallet = await db.get(Wallet, address.lower())
    if not wallet:
        wallet = Wallet(address=address.lower())
        db.add(wallet)

    existing = await db.scalar(
        select(UserFollowedWallet).where(
            UserFollowedWallet.user_id == user_id,
            UserFollowedWallet.wallet_addr == address.lower(),
        )
    )
    if not existing:
        db.add(UserFollowedWallet(user_id=user_id, wallet_addr=address.lower()))
        await db.commit()
    return {"followed": True}


@router.delete("/{address}/follow", status_code=204)
async def unfollow_wallet(
    address: str,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_current_user_id),
):
    row = await db.scalar(
        select(UserFollowedWallet).where(
            UserFollowedWallet.user_id == user_id,
            UserFollowedWallet.wallet_addr == address.lower(),
        )
    )
    if row:
        await db.delete(row)
        await db.commit()
