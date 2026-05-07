"""CLOB REST API client — order books, prices, recent trades."""
from datetime import datetime, timezone
from typing import Any

import httpx
import structlog

from app.config import get_settings

log = structlog.get_logger(__name__)
_settings = get_settings()

_BASE = _settings.clob_api_url


async def get_orderbook(token_id: str, client: httpx.AsyncClient) -> dict | None:
    """Fetch order book for a given token_id (outcome token address)."""
    try:
        resp = await client.get(f"{_BASE}/book", params={"token_id": token_id}, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        return data
    except Exception as exc:
        log.warning("clob.orderbook_error", token_id=token_id, error=str(exc))
        return None


async def get_price(token_id: str, client: httpx.AsyncClient) -> float | None:
    """Fetch mid price for a token."""
    try:
        resp = await client.get(f"{_BASE}/midpoint", params={"token_id": token_id}, timeout=10)
        resp.raise_for_status()
        return float(resp.json().get("mid", 0))
    except Exception as exc:
        log.warning("clob.price_error", token_id=token_id, error=str(exc))
        return None


async def get_last_trade_price(token_id: str, client: httpx.AsyncClient) -> float | None:
    try:
        resp = await client.get(f"{_BASE}/last-trade-price", params={"token_id": token_id}, timeout=10)
        resp.raise_for_status()
        return float(resp.json().get("price", 0))
    except Exception as exc:
        log.warning("clob.last_trade_error", token_id=token_id, error=str(exc))
        return None


def parse_orderbook(raw: dict) -> dict:
    """Normalize raw CLOB order book into standard format."""
    bids = [{"price": float(l["price"]), "size": float(l["size"])} for l in raw.get("bids", [])]
    asks = [{"price": float(l["price"]), "size": float(l["size"])} for l in raw.get("asks", [])]
    bids_sorted = sorted(bids, key=lambda x: x["price"], reverse=True)
    asks_sorted = sorted(asks, key=lambda x: x["price"])

    bid_vol = sum(b["size"] for b in bids_sorted)
    ask_vol = sum(a["size"] for a in asks_sorted)
    total_vol = bid_vol + ask_vol
    imbalance = (bid_vol - ask_vol) / total_vol if total_vol > 0 else 0

    best_bid = bids_sorted[0]["price"] if bids_sorted else None
    best_ask = asks_sorted[0]["price"] if asks_sorted else None
    mid = (best_bid + best_ask) / 2 if best_bid and best_ask else None

    return {
        "bids": bids_sorted,
        "asks": asks_sorted,
        "best_bid": best_bid,
        "best_ask": best_ask,
        "mid": mid,
        "spread": (best_ask - best_bid) if best_bid and best_ask else None,
        "imbalance": imbalance,
        "bid_volume": bid_vol,
        "ask_volume": ask_vol,
    }
