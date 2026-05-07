"""
Persistent WebSocket connection to the Polymarket CLOB market channel.
Reconnects with exponential backoff. Publishes normalized messages to
Redis pub/sub channel 'market:live' as JSON strings.
"""
import asyncio
import json
from datetime import datetime, timezone

import orjson
import structlog
import websockets
from tenacity import AsyncRetrying, wait_exponential, stop_never, before_sleep_log
import logging

from app.config import get_settings
from app.storage.redis_client import get_redis

log = structlog.get_logger(__name__)
_settings = get_settings()

_PING_INTERVAL = 5  # seconds — required by CLOB WS
_CHANNEL = "market:live"

_subscribed_markets: set[str] = set()
_ws_ref: websockets.WebSocketClientProtocol | None = None


async def subscribe_markets(market_ids: list[str]) -> None:
    """Dynamically add markets to the subscription set."""
    _subscribed_markets.update(market_ids)
    if _ws_ref and not _ws_ref.closed:
        await _send_subscription(_ws_ref, market_ids, subscribe=True)


async def _send_subscription(ws, token_ids: list[str], subscribe: bool = True) -> None:
    msg = {
        "auth": {},
        "type": "subscribe" if subscribe else "unsubscribe",
        "markets": token_ids,
        "assets_ids": token_ids,
    }
    await ws.send(orjson.dumps(msg).decode())


async def _handle_message(raw: str) -> None:
    redis = get_redis()
    try:
        data = orjson.loads(raw)
        event_type = data.get("event_type") or data.get("type", "")

        if event_type in ("price_change", "last_trade_price"):
            normalized = {
                "type": "price_tick",
                "market_id": data.get("asset_id") or data.get("market"),
                "outcome_index": 0,
                "price": float(data.get("price", 0) or data.get("last_trade_price", 0)),
                "best_bid": float(data.get("best_bid", 0)) if data.get("best_bid") else None,
                "best_ask": float(data.get("best_ask", 0)) if data.get("best_ask") else None,
                "spread": None,
                "ts": datetime.now(timezone.utc).isoformat(),
            }
            await redis.publish(_CHANNEL, orjson.dumps(normalized).decode())

            # Persist to TimescaleDB (fire-and-forget, don't block WS loop)
            if normalized["market_id"] and normalized["price"]:
                from app.ingestion.tick_writer import write_price_tick
                asyncio.create_task(write_price_tick(
                    market_id=normalized["market_id"],
                    outcome_index=normalized["outcome_index"],
                    price=normalized["price"],
                    best_bid=normalized.get("best_bid"),
                    best_ask=normalized.get("best_ask"),
                ))

        elif event_type == "book":
            from app.ingestion.clob_client import parse_orderbook
            parsed = parse_orderbook(data)
            normalized = {
                "type": "orderbook_update",
                "market_id": data.get("asset_id") or data.get("market"),
                "bids": parsed["bids"],
                "asks": parsed["asks"],
                "imbalance": parsed["imbalance"],
                "ts": datetime.now(timezone.utc).isoformat(),
            }
            await redis.publish(_CHANNEL, orjson.dumps(normalized).decode())

            if normalized["market_id"]:
                from app.ingestion.tick_writer import write_orderbook_snapshot
                asyncio.create_task(write_orderbook_snapshot(
                    market_id=normalized["market_id"],
                    bids=parsed["bids"],
                    asks=parsed["asks"],
                    imbalance=parsed["imbalance"],
                ))

    except Exception as exc:
        log.warning("clob_ws.handle_error", error=str(exc))
    finally:
        await redis.aclose()


async def _run_connection() -> None:
    global _ws_ref
    log.info("clob_ws.connecting", url=_settings.clob_ws_url)

    async with websockets.connect(
        _settings.clob_ws_url,
        ping_interval=None,  # We handle pings manually
        close_timeout=10,
    ) as ws:
        _ws_ref = ws
        log.info("clob_ws.connected")

        if _subscribed_markets:
            await _send_subscription(ws, list(_subscribed_markets))

        ping_task = asyncio.create_task(_ping_loop(ws))
        try:
            async for message in ws:
                await _handle_message(message)
        finally:
            ping_task.cancel()
            _ws_ref = None


async def _ping_loop(ws) -> None:
    while True:
        await asyncio.sleep(_PING_INTERVAL)
        try:
            await ws.ping()
        except Exception:
            break


async def run_forever() -> None:
    """Start the WebSocket connection with infinite retry. Call once at app startup."""
    async for attempt in AsyncRetrying(
        wait=wait_exponential(multiplier=1, min=1, max=60),
        stop=stop_never,
        before_sleep=before_sleep_log(logging.getLogger(__name__), logging.WARNING),
        reraise=False,
    ):
        with attempt:
            await _run_connection()
