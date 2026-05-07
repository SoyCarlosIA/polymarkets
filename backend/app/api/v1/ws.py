"""WebSocket endpoint — authenticated real-time feed."""
import uuid
import jwt as pyjwt
import orjson
import structlog
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, status

from app.auth.jwt import decode_token
from app.workers.broadcast import register, unregister, update_subscription

router = APIRouter(tags=["websocket"])
log = structlog.get_logger(__name__)


@router.websocket("/ws/live")
async def ws_live(websocket: WebSocket):
    await websocket.accept()
    ws_id = str(uuid.uuid4())

    # First message must be a subscribe envelope with JWT
    try:
        raw = await websocket.receive_text()
        init = orjson.loads(raw)
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    token = init.get("token")
    if not token:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    try:
        payload = decode_token(token)
        user_id = payload["sub"]
    except pyjwt.InvalidTokenError:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    channels = init.get("channels", ["markets"])
    market_ids = init.get("market_ids", [])

    # Attach user_id to ws object so broadcaster can filter HIL messages
    websocket._user_id = user_id  # type: ignore[attr-defined]
    register(ws_id, websocket, channels, market_ids)
    log.info("ws.connected", ws_id=ws_id, user_id=user_id)

    try:
        await websocket.send_text(orjson.dumps({"type": "connected", "ws_id": ws_id}).decode())
        while True:
            raw = await websocket.receive_text()
            try:
                msg = orjson.loads(raw)
                if msg.get("type") == "subscribe":
                    update_subscription(ws_id, msg.get("channels", channels), msg.get("market_ids", []))
            except Exception:
                pass
    except WebSocketDisconnect:
        pass
    finally:
        unregister(ws_id)
        log.info("ws.disconnected", ws_id=ws_id)
