"""
Queries the Polymarket subgraph on The Graph for on-chain trade history
and wallet positions. Rate-limited to stay within the 100k/month free tier.
"""
import asyncio
from datetime import datetime, timezone
from typing import Any

import httpx
import structlog
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy import select, update

from app.config import get_settings
from app.models.wallet import Wallet
from app.models.timeseries import Trade
from app.storage.database import AsyncSessionLocal

log = structlog.get_logger(__name__)
_settings = get_settings()

_SUBGRAPH_URL = _settings.graph_api_url
_QUERY_BUDGET_PER_HOUR = 150  # stay well within 100k/month (= ~140/hour)
_query_count = 0
_last_reset = datetime.now(timezone.utc)


async def _query(query: str, variables: dict, client: httpx.AsyncClient) -> dict | None:
    global _query_count, _last_reset

    # Reset hourly budget counter
    now = datetime.now(timezone.utc)
    if (now - _last_reset).seconds >= 3600:
        _query_count = 0
        _last_reset = now

    if _query_count >= _QUERY_BUDGET_PER_HOUR:
        log.warning("graph.rate_limit_hit")
        return None

    try:
        resp = await client.post(
            _SUBGRAPH_URL,
            json={"query": query, "variables": variables},
            timeout=30,
        )
        resp.raise_for_status()
        _query_count += 1
        data = resp.json()
        if "errors" in data:
            log.warning("graph.query_error", errors=data["errors"])
            return None
        return data.get("data")
    except Exception as exc:
        log.error("graph.request_error", error=str(exc))
        return None


_TOP_TRADERS_QUERY = """
query TopTraders($first: Int!, $skip: Int!) {
  fpmmTrades(
    first: $first
    skip: $skip
    orderBy: collateralAmount
    orderDirection: desc
    where: { type: Buy }
  ) {
    id
    transactionHash
    trader { id }
    fpmm { id }
    collateralAmount
    outcomeIndex
    outcomeTokensMinted
    creationTimestamp
    type
  }
}
"""

_WALLET_TRADES_QUERY = """
query WalletTrades($trader: String!, $first: Int!, $skip: Int!) {
  fpmmTrades(
    first: $first
    skip: $skip
    where: { trader: $trader }
    orderBy: creationTimestamp
    orderDirection: desc
  ) {
    id
    transactionHash
    fpmm { id }
    collateralAmount
    outcomeIndex
    creationTimestamp
    type
  }
}
"""


async def _upsert_trades(raw_trades: list[dict]) -> None:
    if not raw_trades:
        return

    rows = []
    wallet_addrs: set[str] = set()
    for t in raw_trades:
        trader_id = t.get("trader", {}).get("id") or ""
        market_id = t.get("fpmm", {}).get("id") or ""
        tx_hash = t.get("transactionHash") or t.get("id", "")
        ts = int(t.get("creationTimestamp", 0))
        side = "BUY" if t.get("type") in ("Buy", "buy") else "SELL"
        usdc = float(t.get("collateralAmount", 0)) / 1e6

        rows.append({
            "tx_hash": tx_hash,
            "time": datetime.fromtimestamp(ts, tz=timezone.utc) if ts else datetime.now(timezone.utc),
            "market_id": market_id,
            "wallet_addr": trader_id.lower(),
            "side": side,
            "outcome_index": int(t.get("outcomeIndex", 0)),
            "price": None,
            "size": float(t.get("outcomeTokensMinted", 0)) / 1e6,
            "usdc_value": usdc,
        })
        if trader_id:
            wallet_addrs.add(trader_id.lower())

    async with AsyncSessionLocal() as db:
        # Upsert wallets
        wallet_rows = [{"address": addr, "trade_count": 0} for addr in wallet_addrs]
        if wallet_rows:
            ws = pg_insert(Wallet).values(wallet_rows)
            ws = ws.on_conflict_do_update(
                index_elements=["address"],
                set_={"last_active": datetime.now(timezone.utc)},
            )
            await db.execute(ws)

        # Upsert trades (ignore duplicates by tx_hash)
        if rows:
            stmt = pg_insert(Trade).values(rows)
            stmt = stmt.on_conflict_do_nothing(index_elements=["tx_hash"])
            await db.execute(stmt)

        await db.commit()


async def poll_top_traders(pages: int = 3) -> None:
    """Fetch top traders by volume from The Graph. Called by scheduler every 5 min."""
    log.info("graph.poll_start")
    async with httpx.AsyncClient() as client:
        total = 0
        for page in range(pages):
            data = await _query(
                _TOP_TRADERS_QUERY,
                {"first": 100, "skip": page * 100},
                client,
            )
            if not data:
                break
            trades = data.get("fpmmTrades", [])
            await _upsert_trades(trades)
            total += len(trades)
            if len(trades) < 100:
                break
    log.info("graph.poll_done", total=total)


async def poll_wallet_trades(wallet_addr: str) -> None:
    """Fetch full trade history for a specific wallet address."""
    async with httpx.AsyncClient() as client:
        data = await _query(
            _WALLET_TRADES_QUERY,
            {"trader": wallet_addr, "first": 200, "skip": 0},
            client,
        )
        if data:
            await _upsert_trades(data.get("fpmmTrades", []))
