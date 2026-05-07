import asyncio
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.ingestion.clob_ws import run_forever as run_clob_ws
from app.ingestion.poller import create_scheduler
from app.workers.broadcast import run_broadcaster

log = structlog.get_logger(__name__)
_settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("startup.begin", environment=_settings.environment)

    # Start background services
    scheduler = create_scheduler()
    scheduler.start()

    ws_task = asyncio.create_task(run_clob_ws(), name="clob_ws")
    broadcast_task = asyncio.create_task(run_broadcaster(), name="broadcaster")

    # Kick off initial market poll immediately (don't wait 60s)
    from app.ingestion.gamma_client import poll_markets
    asyncio.create_task(poll_markets(), name="initial_market_poll")

    log.info("startup.done")
    yield

    log.info("shutdown.begin")
    ws_task.cancel()
    broadcast_task.cancel()
    scheduler.shutdown(wait=False)
    log.info("shutdown.done")


def create_app() -> FastAPI:
    app = FastAPI(
        title="Polymarket Intelligence Platform",
        description="Real-time Polymarket monitoring, anomaly detection, and copy trading",
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/api/docs" if _settings.is_dev else None,
        redoc_url="/api/redoc" if _settings.is_dev else None,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=_settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register routers
    from app.api.v1.auth import router as auth_router
    from app.api.v1.markets import router as markets_router
    from app.api.v1.anomalies import router as anomalies_router
    from app.api.v1.wallets import router as wallets_router
    from app.api.v1.ws import router as ws_router
    from app.api.v1.health import router as health_router

    prefix = "/api/v1"
    app.include_router(auth_router, prefix=prefix)
    app.include_router(markets_router, prefix=prefix)
    app.include_router(anomalies_router, prefix=prefix)
    app.include_router(wallets_router, prefix=prefix)
    app.include_router(ws_router, prefix=prefix)
    app.include_router(health_router, prefix=prefix)

    return app


app = create_app()
