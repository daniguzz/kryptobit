"""
fetch_news.py
─────────────
Henter kryptonyheter fra:
  1. RSS-feeds (CoinDesk, CoinTelegraph, Decrypt) – ingen nøkkel kreves
  2. CryptoPanic (valgfri, krever gratis API-nøkkel)
  3. Fear & Greed Index (Alternative.me) – ingen nøkkel kreves
"""

import os
import xml.etree.ElementTree as ET
from datetime import datetime
import requests
from dotenv import load_dotenv

load_dotenv()

# ─── RSS Feeds ──────────────────────────────────────────────

DEFAULT_FEEDS = [
    ("CoinDesk", "https://www.coindesk.com/arc/outboundfeeds/rss/"),
    ("CoinTelegraph", "https://cointelegraph.com/rss"),
    ("Decrypt", "https://decrypt.co/feed"),
]


def _parse_rss(source: str, xml_text: str, limit: int = 10) -> list[dict]:
    """Parse en standard RSS 2.0 XML-streng til en liste med artikler."""
    articles = []
    try:
        root = ET.fromstring(xml_text)
        items = root.findall(".//item")
        for item in items[:limit]:
            title_elem = item.find("title")
            title = title_elem.text.strip() if title_elem is not None and title_elem.text else ""
            link_elem = item.find("link")
            link = link_elem.text.strip() if link_elem is not None and link_elem.text else ""
            pub_date_elem = item.find("pubDate")
            pub_date = pub_date_elem.text.strip() if pub_date_elem is not None and pub_date_elem.text else ""
            desc_elem = item.find("description")
            desc = desc_elem.text.strip() if desc_elem is not None and desc_elem.text else ""
            categories = [c.text for c in item.findall("category") if c is not None and c.text]
            if title:
                articles.append({
                    "title": title,
                    "url": link,
                    "source": source,
                    "published_at": pub_date,
                    "description": desc[:200],
                    "categories": categories,
                })
    except ET.ParseError as e:
        print(f"  ⚠ Kunne ikke parse RSS fra {source}: {e}")
    return articles


def fetch_rss_news(limit_per_feed: int = 10) -> list[dict]:
    """
    Hent nyheter fra RSS-feeds definert i .env (eller standardliste).
    Krever ingen API-nøkler – helt gratis.
    """
    feeds = []
    # Les fra .env hvis tilgjengelig, ellers bruk standarder
    env_feeds = {
        "CoinDesk": os.getenv("RSS_COINDESK"),
        "CoinTelegraph": os.getenv("RSS_COINTELEGRAPH"),
        "Decrypt": os.getenv("RSS_DECRYPT"),
    }
    for name, url in env_feeds.items():
        if url:
            feeds.append((name, url))
    if not feeds:
        feeds = DEFAULT_FEEDS

    all_articles = []
    for source, url in feeds:
        try:
            print(f"  📡 Henter RSS fra {source}...")
            resp = requests.get(url, timeout=15, headers={
                "User-Agent": "KryptoBot/1.0 RSS Reader"
            })
            resp.raise_for_status()
            articles = _parse_rss(source, resp.text, limit_per_feed)
            all_articles.extend(articles)
            print(f"     ✅ {len(articles)} artikler fra {source}")
        except requests.RequestException as e:
            print(f"  ⚠ Feilet for {source}: {e}")

    # Sortér etter publiseringsdato (nyeste først)
    all_articles.sort(key=lambda a: a.get("published_at", ""), reverse=True)
    return all_articles


# ─── CryptoPanic (valgfri, med API-nøkkel) ──────────────────

CRYPTOPANIC_BASE = "https://cryptopanic.com/api/free/v1"


def fetch_cryptopanic_news(limit: int = 20) -> list[dict]:
    """Hent viktige nyheter fra CryptoPanic (krever API-nøkkel i .env)."""
    api_key = os.getenv("CRYPTOPANIC_API_KEY", "")
    if not api_key:
        print("  ℹ  CRYPTOPANIC_API_KEY ikke satt – hopper over CryptoPanic.")
        return []

    url = f"{CRYPTOPANIC_BASE}/posts/"
    params = {
        "auth_token": api_key,
        "filter": "important",
        "kind": "news",
        "regions": "en",
    }
    try:
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        results = resp.json().get("results", [])
    except requests.RequestException as e:
        print(f"  ⚠ CryptoPanic feilet: {e}")
        return []

    news = []
    for item in results[:limit]:
        news.append({
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "source": "CryptoPanic/" + item.get("source", {}).get("title", ""),
            "published_at": item.get("published_at", ""),
            "currencies": [c.get("code", "") for c in item.get("currencies", [])],
            "votes": {
                "positive": item.get("votes", {}).get("positive", 0),
                "negative": item.get("votes", {}).get("negative", 0),
                "important": item.get("votes", {}).get("important", 0),
            },
        })
    return news


# ─── Fear & Greed Index ─────────────────────────────────────

FEAR_GREED_URL = "https://api.alternative.me/fng/"


def fetch_fear_greed(limit: int = 7) -> dict:
    """Hent Fear & Greed Index fra Alternative.me (ingen nøkkel kreves)."""
    try:
        params = {"limit": limit, "format": "json"}
        resp = requests.get(FEAR_GREED_URL, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json().get("data", [])
    except requests.RequestException as e:
        print(f"  ⚠ Fear & Greed feilet: {e}")
        return {"current": 50, "label": "Neutral", "history": []}

    if not data:
        return {"current": 50, "label": "Neutral", "history": []}

    current = data[0]
    return {
        "current": int(current.get("value", 50)),
        "label": current.get("value_classification", "Neutral"),
        "history": [
            {
                "value": int(d["value"]),
                "label": d["value_classification"],
                "timestamp": d["timestamp"],
            }
            for d in data
        ],
    }


# ─── Samle alt ──────────────────────────────────────────────

def fetch_all_news_data() -> dict:
    """Hovedfunksjon: henter RSS-nyheter, CryptoPanic, og sentiment."""
    print("📰 Henter kryptonyheter via RSS...")
    rss_news = fetch_rss_news()

    print("📰 Henter CryptoPanic-nyheter...")
    cp_news = fetch_cryptopanic_news()

    print("😱 Henter Fear & Greed Index...")
    fear_greed = fetch_fear_greed()

    # Kombiner alle nyheter (RSS først, deretter CryptoPanic)
    all_news = rss_news + cp_news

    return {
        "news": all_news,
        "rss_news": rss_news,
        "cryptopanic_news": cp_news,
        "fear_greed": fear_greed,
    }


if __name__ == "__main__":
    import json
    data = fetch_all_news_data()
    print(f"\n{'=' * 50}")
    print(f"✅ Totalt {len(data['news'])} nyheter:")
    print(f"   RSS: {len(data['rss_news'])} artikler")
    print(f"   CryptoPanic: {len(data['cryptopanic_news'])} artikler")
    print(f"   Fear & Greed: {data['fear_greed']['current']} ({data['fear_greed']['label']})")
    print(f"\n🔝 Topp 5 overskrifter:")
    for n in data["news"][:5]:
        print(f"   [{n['source']}] {n['title']}")
