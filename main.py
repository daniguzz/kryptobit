"""
main.py – Orkestreringslagret for KryptoBot.
Binder sammen alle execution-skriptene i riktig rekkefølge:
1. Hent markedsdata  2. Hent nyheter  3. Beregn indikatorer
4. Send til AI for analyse  5. Generer HTML  6. Send e-post
"""
import json, os, sys
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE = Path(__file__).parent
TMP = BASE / ".tmp"
TMP.mkdir(exist_ok=True)

sys.path.insert(0, str(BASE))
from execution.fetch_market_data import fetch_all_market_data
from execution.fetch_news import fetch_all_news_data
from execution.calculate_indicators import calculate_all_indicators
from execution.generate_email_html import generate_email_html
from execution.send_email import send_email


def run_pipeline():
    print("=" * 50)
    print(f"🪙 KryptoBot – {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 50)

    # Steg 1: Hent markedsdata
    print("\n[1/5] Henter markedsdata...")
    market = fetch_all_market_data()

    # Steg 2: Hent nyheter + sentiment
    print("\n[2/5] Henter nyheter og sentiment...")
    news_data = fetch_all_news_data()

    # Steg 3: Beregn indikatorer
    print("\n[3/5] Beregner tekniske indikatorer...")
    indicators = calculate_all_indicators(market.get("ohlcv", {}))

    # Lagre rådata for debugging
    daily = {**market, **news_data, "indicators": indicators}
    raw_path = TMP / "daily_data.json"
    with open(raw_path, "w") as f:
        json.dump(daily, f, indent=2, default=str)
    print(f"  💾 Rådata lagret: {raw_path}")

    # Steg 4: AI-analyse (eller fallback til mock)
    print("\n[4/5] Genererer analyse...")
    analysis = generate_analysis_fallback(daily)

    # Steg 5: Generer HTML og send
    print("\n[5/5] Genererer e-post og sender...")
    html = generate_email_html(analysis)
    html_path = TMP / "daily_email.html"
    with open(html_path, "w") as f:
        f.write(html)
    print(f"  💾 HTML lagret: {html_path}")

    subject = f"🪙 KryptoBot – Daglig Rapport {analysis['date']}"
    send_email(subject, html)
    print("\n✅ Pipeline fullført!")


def generate_analysis_fallback(data: dict) -> dict:
    """
    Prøver OpenAI API først. Hvis nøkkel mangler, lager en
    enkel regelbasert analyse (fallback).
    """
    api_key = os.getenv("OPENAI_API_KEY", "")
    if api_key:
        return generate_with_ai(data, api_key)
    print("  ⚠ OPENAI_API_KEY mangler – bruker regelbasert fallback.")
    return generate_rule_based(data)


def generate_with_ai(data: dict, api_key: str) -> dict:
    """Send data + directive til OpenAI og få strukturert analyse."""
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    directive_path = BASE / "directives" / "daily_crypto_analysis.md"
    directive = directive_path.read_text() if directive_path.exists() else ""
    prompt = f"{directive}\n\n## Dagens Data\n```json\n{json.dumps(data, default=str)[:12000]}\n```"
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"system","content":"Du er en konservativ kryptoanalytiker."},
                  {"role":"user","content":prompt}],
        response_format={"type":"json_object"},
        temperature=0.3,
    )
    return json.loads(resp.choices[0].message.content)


def generate_rule_based(data: dict) -> dict:
    """Enkel regelbasert analyse som fallback uten AI."""
    today = datetime.now().strftime("%Y-%m-%d")
    fg = data.get("fear_greed", {})
    fg_val = fg.get("current", 50)
    fg_label = fg.get("label", "Neutral")
    indicators = data.get("indicators", {})
    suggestions = []
    for sym, ind in indicators.items():
        if isinstance(ind, dict) and "signals" in ind:
            sigs = ind["signals"]
            price = ind.get("current_price", 0)
            if "RSI Oversold (<30)" in sigs and any("Bullish" in s for s in sigs):
                suggestions.append({
                    "coin": sym.replace("USDT",""), "action": "KJØP",
                    "timeframe": "Kortsiktig", "entry_price": round(price, 2),
                    "stop_loss": round(price * 0.95, 2),
                    "take_profit": round(price * 1.08, 2),
                    "confidence": "Middels",
                    "reasoning": f"RSI oversold + MACD bullish signal for {sym}."
                })
    trending = [{"coin": t.get("symbol",""), "reason": f"Topp trending (rank #{t.get('score',0)+1})"}
                for t in data.get("trending", [])[:5]]
    news_hl = [{"title": n.get("title",""), "sentiment": "nøytral", "relevance": "Aktuell nyhet"}
               for n in data.get("news", [])[:5]]
    return {
        "date": today, "fear_greed_value": fg_val,
        "market_summary": f"Fear & Greed Index er {fg_val} ({fg_label}). Markedet viser {'forsiktighet' if fg_val < 40 else 'optimisme' if fg_val < 70 else 'sterk grådighet'}.",
        "fear_greed_analysis": f"{fg_label} ({fg_val}/100)",
        "trending_markets": trending, "trading_suggestions": suggestions[:3],
        "news_highlights": news_hl,
        "disclaimer": "Denne rapporten er kun til informasjonsformål og utgjør ikke finansiell rådgivning. Gjør alltid din egen research."
    }

if __name__ == "__main__":
    run_pipeline()
