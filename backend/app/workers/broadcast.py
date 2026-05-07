"""
Subscribes to Redis pub/sub channels and fans out messages to all
connected WebSocket clients that have subscribed to those channels.
"""
import asyncio
import structlog
from redis.asyncio.client import PubSub

from app.storage.redis_client import get_redis

log = structlog.get_logger(__name__)

# Registry: ws_id → (websocket, subscribed_channels, subscribed_market_ids)
_connections: dict[str, tuple] = {}

_CHANNELS = ["market:live", "analytics:events", "hil:notifications"]


def register(ws_id: str, ws, channels: list[str], market_ids: list[str]) -> None:
    _connections[ws_id] = (ws, set(channels), set(market_ids))


def unregister(ws_id: str) -> None:
    _connections.pop(ws_id, None)


def update_subscription(ws_id: str, channels: list[str], market_ids: list[str]) -> None:
    if ws_id in _connections:
        ws, _, _ = _connections[ws_id]
        _connections[ws_id] = (ws, set(channels), set(market_ids))


async def _route_message(redis_channel: str, raw: str) -> None:
    import orjson
    try:
        msg = orjson.loads(raw)
    except Exception:
        return

    msg_type = msg.get("type", "")
    market_id = msg.get("market_id")

    for ws_id, (ws, channels, market_ids) in list(_connections.items()):
        try:
            should_send = False

            if redis_channel == "market:live":
                if "markets" in channels:
                    # Only send if client subscribed to this specific market (or all)
                    if not market_ids or market_id in market_ids:
                        should_send = True

            elif redis_channel == "analytics:events":
                if msg_type == "anomaly" and "anomalies" in channels:
                    should_send = True
                elif msg_type in ("signal",) and "signals" in channels:
                    should_send = True

            elif redis_channel == "hil:notifications":
                if "hil" in channels:
                    user_id = msg.get("user_id")
                    ws_user_id = getattr(ws, "_user_id", None)
                    if user_id and ws_user_id and str(user_id) == str(ws_user_id):
                        should_send = True

            if should_send:
                await ws.send_text(raw)

        except Exception as exc:
            log.warning("broadcast.send_error", ws_id=ws_id, error=str(exc))
            unregister(ws_id)


async def run_broadcaster() -> None:
    """Subscribe to all Redis channels and fan out to WebSocket clients forever."""
    redis = get_redis()
    pubsub: PubSub = redis.pubsub()
    await pubsub.subscribe(*_CHANNELS)
    log.info("broadcaster.started", channels=_CHANNELS)

    try:
        async for message in pubsub.listen():
            if message["type"] != "message":
                continue
            channel = message["channel"]
            data = message["data"]
            if isinstance(data, bytes):
                data = data.decode()
            await _route_message(channel, data)
    except asyncio.CancelledError:
        pass
    finally:
        await pubsub.unsubscribe()
        await redis.aclose()
        log.info("broadcaster.stopped")
