"""
generate_email_html.py – Genererer en visuelt tiltalende HTML-e-post fra analysedata.
"""

def generate_email_html(analysis: dict) -> str:
    date = analysis.get("date", "Ukjent dato")
    summary = analysis.get("market_summary", "")
    fg = analysis.get("fear_greed_analysis", "")
    trending = analysis.get("trending_markets", [])
    suggestions = analysis.get("trading_suggestions", [])
    news = analysis.get("news_highlights", [])
    disclaimer = analysis.get("disclaimer", "Kun til informasjonsformål.")

    # Fear & Greed gauge
    fg_value = analysis.get("fear_greed_value", 50)
    fg_color = "#ef4444" if fg_value < 30 else "#f59e0b" if fg_value < 55 else "#22c55e" if fg_value < 75 else "#3b82f6"

    trending_html = ""
    for t in trending:
        trending_html += f'<span style="display:inline-block;background:#1e293b;border-radius:20px;padding:6px 14px;margin:4px;font-size:13px;color:#94a3b8;">{t.get("coin","")} – {t.get("reason","")}</span>'

    suggestions_html = ""
    for s in suggestions:
        action = s.get("action", "HOLD")
        color = "#22c55e" if "KJØP" in action.upper() else "#ef4444" if "SELG" in action.upper() else "#f59e0b"
        badge = f'<span style="background:{color};color:#fff;padding:3px 10px;border-radius:12px;font-size:12px;font-weight:700;">{action}</span>'
        conf = s.get("confidence", "Middels")
        conf_color = "#22c55e" if conf == "Høy" else "#f59e0b" if conf == "Middels" else "#94a3b8"
        suggestions_html += f'''
        <div style="background:#0f172a;border:1px solid #1e293b;border-radius:12px;padding:18px;margin-bottom:12px;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
            <span style="font-size:18px;font-weight:700;color:#f1f5f9;">{s.get("coin","")}</span>
            <span>{badge} <span style="color:{conf_color};font-size:12px;margin-left:6px;">{conf}</span></span>
          </div>
          <div style="color:#94a3b8;font-size:13px;margin-bottom:10px;">{s.get("timeframe","")} posisjon</div>
          <table style="width:100%;border-collapse:collapse;">
            <tr>
              <td style="padding:6px 0;color:#64748b;font-size:12px;">Entry</td>
              <td style="padding:6px 0;color:#64748b;font-size:12px;">Stop-Loss</td>
              <td style="padding:6px 0;color:#64748b;font-size:12px;">Take-Profit</td>
            </tr>
            <tr>
              <td style="color:#f1f5f9;font-weight:600;font-size:15px;">${s.get("entry_price",0):,.2f}</td>
              <td style="color:#ef4444;font-weight:600;font-size:15px;">${s.get("stop_loss",0):,.2f}</td>
              <td style="color:#22c55e;font-weight:600;font-size:15px;">${s.get("take_profit",0):,.2f}</td>
            </tr>
          </table>
          <div style="margin-top:10px;padding-top:10px;border-top:1px solid #1e293b;color:#cbd5e1;font-size:13px;line-height:1.5;">{s.get("reasoning","")}</div>
        </div>'''

    news_html = ""
    for n in news:
        sent = n.get("sentiment", "nøytral")
        sc = "#22c55e" if sent == "bullish" else "#ef4444" if sent == "bearish" else "#94a3b8"
        dot = f'<span style="color:{sc};font-size:20px;line-height:1;">●</span>'
        news_html += f'''<div style="padding:10px 0;border-bottom:1px solid #1e293b;display:flex;gap:10px;align-items:flex-start;">
          {dot}<div><div style="color:#e2e8f0;font-size:14px;">{n.get("title","")}</div>
          <div style="color:#64748b;font-size:12px;margin-top:3px;">{n.get("relevance","")}</div></div></div>'''

    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"></head>
<body style="margin:0;padding:0;background:#020617;font-family:'Segoe UI',Arial,sans-serif;">
<div style="max-width:640px;margin:0 auto;background:#020617;">
  <!-- Header -->
  <div style="background:linear-gradient(135deg,#0f172a 0%,#1e1b4b 50%,#0f172a 100%);padding:32px 28px;text-align:center;border-bottom:1px solid #1e293b;">
    <div style="font-size:28px;font-weight:800;color:#f1f5f9;letter-spacing:-0.5px;">🪙 KryptoBot</div>
    <div style="color:#64748b;font-size:14px;margin-top:6px;">Daglig Markedsrapport – {date}</div>
  </div>
  <!-- Fear & Greed -->
  <div style="padding:24px 28px;">
    <div style="background:linear-gradient(135deg,#0f172a,#1a1a2e);border:1px solid #1e293b;border-radius:16px;padding:20px;text-align:center;">
      <div style="color:#64748b;font-size:12px;text-transform:uppercase;letter-spacing:1px;">Fear & Greed Index</div>
      <div style="font-size:48px;font-weight:800;color:{fg_color};margin:8px 0;">{fg_value}</div>
      <div style="color:#94a3b8;font-size:14px;">{fg}</div>
    </div>
  </div>
  <!-- Markedsoversikt -->
  <div style="padding:0 28px 24px;">
    <h2 style="color:#f1f5f9;font-size:18px;margin:0 0 12px;">📊 Markedsoversikt</h2>
    <div style="color:#cbd5e1;font-size:14px;line-height:1.6;">{summary}</div>
  </div>
  <!-- Trending -->
  <div style="padding:0 28px 24px;">
    <h2 style="color:#f1f5f9;font-size:18px;margin:0 0 12px;">🔥 Trending Markets</h2>
    <div>{trending_html if trending_html else '<span style="color:#64748b;">Ingen spesielle trending-markeder i dag.</span>'}</div>
  </div>
  <!-- Handelsforslag -->
  <div style="padding:0 28px 24px;">
    <h2 style="color:#f1f5f9;font-size:18px;margin:0 0 12px;">💡 Handelsforslag</h2>
    {suggestions_html if suggestions_html else '<div style="color:#64748b;">Ingen konservative signaler i dag – avvent bedre oppsett.</div>'}
  </div>
  <!-- Nyheter -->
  <div style="padding:0 28px 24px;">
    <h2 style="color:#f1f5f9;font-size:18px;margin:0 0 12px;">📰 Nyheter</h2>
    {news_html if news_html else '<div style="color:#64748b;">Ingen viktige nyheter.</div>'}
  </div>
  <!-- Footer -->
  <div style="padding:24px 28px;border-top:1px solid #1e293b;text-align:center;">
    <div style="color:#475569;font-size:11px;line-height:1.6;">{disclaimer}</div>
    <div style="color:#334155;font-size:11px;margin-top:8px;">KryptoBot · Bygget med Antigravity</div>
  </div>
</div></body></html>'''


if __name__ == "__main__":
    mock = {
        "date": "2026-03-03",
        "market_summary": "Bitcoin holder seg stabilt rundt $95k.",
        "fear_greed_analysis": "Moderat grådighet – markedet er optimistisk men ikke euforisk.",
        "fear_greed_value": 62,
        "trending_markets": [{"coin": "SOL", "reason": "DeFi-volum øker"}],
        "trading_suggestions": [{"coin":"BTC","action":"KJØP","timeframe":"Langsiktig","entry_price":94500,"stop_loss":85000,"take_profit":110000,"confidence":"Middels","reasoning":"Test"}],
        "news_highlights": [{"title":"SEC godkjenner ny ETF","sentiment":"bullish","relevance":"Positivt for institusjonell adopsjon"}],
        "disclaimer": "Kun til informasjonsformål."
    }
    print(generate_email_html(mock)[:500])
