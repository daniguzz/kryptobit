"""
fetch_market_data.py
────────────────────
Henter markedsdata fra CoinGecko (trending + topp-coins) og
Binance (historiske OHLCV lysestaker) for teknisk analyse.

Alle endepunkter er offentlige og krever ingen API-nøkkel.
CoinGecko har en rate-limit på ~10-30 kall/min (gratisversjon).
"""

import requests
import time
from datetime import datetime


# ─── CoinGecko ──────────────────────────────────────────────

COINGECKO_BASE = "https://api.coingecko.com/api/v3"


def fetch_trending_coins() -> list[dict]:
    """Hent coins som trender akkurat nå (CoinGecko /search/trending)."""
    url = f"{COINGECKO_BASE}/search/trending"
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    data = resp.json()

    trending = []
    for item in data.get("coins", []):
        coin = item["item"]
        trending.append({
            "id": coin.get("id"),
            "name": coin.get("name"),
            "symbol": coin.get("symbol", "").upper(),
            "market_cap_rank": coin.get("market_cap_rank"),
            "price_btc": coin.get("price_btc", 0),
            "score": coin.get("score", 0),
            "thumb": coin.get("thumb", ""),
        })
    return trending


def fetch_top_coins(vs_currency: str = "usd", count: int = 20) -> list[dict]:
    """Hent topp coins etter market cap (CoinGecko /coins/markets)."""
    url = f"{COINGECKO_BASE}/coins/markets"
    params = {
        "vs_currency": vs_currency,
        "order": "market_cap_desc",
        "per_page": count,
        "page": 1,
        "sparkline": "false",
        "price_change_percentage": "24h,7d,30d",
    }
    resp = requests.get(url, params=params, timeout=15)
    resp.raise_for_status()

    coins = []
    for c in resp.json():
        coins.append({
            "id": c["id"],
            "symbol": c["symbol"].upper(),
            "name": c["name"],
            "current_price": c["current_price"],
            "market_cap": c["market_cap"],
            "market_cap_rank": c["market_cap_rank"],
            "total_volume": c["total_volume"],
            "price_change_24h": c.get("price_change_percentage_24h", 0),
            "price_change_7d": c.get("price_change_percentage_7d_in_currency", 0),
            "price_change_30d": c.get("price_change_percentage_30d_in_currency", 0),
            "image": c.get("image", ""),
        })
    return coins


# ─── Binance ────────────────────────────────────────────────

BINANCE_BASE = "https://api.binance.com/api/v3"

# Vanlige trading-par vi henter lysestaker for
DEFAULT_SYMBOLS = [
    "BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT",
    "ADAUSDT", "AVAXUSDT", "DOTUSDT", "LINKUSDT", "MATICUSDT",
]


def fetch_ohlcv(symbol: str = "BTCUSDT", interval: str = "1d",
                limit: int = 200) -> list[dict]:
    """Hent OHLCV-lysestaker fra Binance (public endpoint, ingen nøkkel)."""
    url = f"{BINANCE_BASE}/klines"
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    resp = requests.get(url, params=params, timeout=15)
    resp.raise_for_status()

    candles = []
    for c in resp.json():
        candles.append({
            "open_time": c[0],
            "open": float(c[1]),
            "high": float(c[2]),
            "low": float(c[3]),
            "close": float(c[4]),
            "volume": float(c[5]),
            "close_time": c[6],
        })
    return candles


def fetch_all_ohlcv(symbols: list[str] | None = None,
                    interval: str = "1d", limit: int = 200) -> dict:
    """Hent OHLCV for flere symboler. Returnerer {SYMBOL: [candles]}."""
    symbols = symbols or DEFAULT_SYMBOLS
    result = {}
    for sym in symbols:
        try:
            result[sym] = fetch_ohlcv(sym, interval, limit)
        except requests.RequestException as e:
            print(f"  ⚠ Feilet for {sym}: {e}")
            result[sym] = []
        time.sleep(0.2)  # Respekter rate limits
    return result


# ─── Samle alt ──────────────────────────────────────────────

def fetch_all_market_data() -> dict:
    """Hovedfunksjon: henter trending, topp-coins, og OHLCV i én pakke."""
    print("📊 Henter trending coins...")
    trending = fetch_trending_coins()

    print("📈 Henter topp-20 coins (priser)...")
    top_coins = fetch_top_coins()
    time.sleep(1)  # CoinGecko rate limiter

    print("🕯️  Henter OHLCV-data fra Binance...")
    ohlcv = fetch_all_ohlcv()

    return {
        "timestamp": datetime.utcnow().isoformat(),
        "trending": trending,
        "top_coins": top_coins,
        "ohlcv": ohlcv,
    }


if __name__ == "__main__":
    import json
    data = fetch_all_market_data()
    print(json.dumps(data, indent=2, default=str)[:2000])
    print(f"\n✅ Hentet {len(data['top_coins'])} coins, "
          f"{len(data['trending'])} trending, "
          f"{len(data['ohlcv'])} OHLCV-serier")
