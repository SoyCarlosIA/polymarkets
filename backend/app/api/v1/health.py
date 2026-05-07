from fastapi import APIRouter
from app.storage.redis_client import get_redis

router = APIRouter(tags=["health"])


@router.get("/health")
async def health():
    redis = get_redis()
    try:
        await redis.ping()
        redis_ok = True
    except Exception:
        redis_ok = False
    finally:
        await redis.aclose()
    return {"status": "ok", "redis": redis_ok}
