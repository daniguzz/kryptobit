"""
calculate_indicators.py
───────────────────────
Beregner tekniske indikatorer (RSI, MACD, SMA 50/200) fra OHLCV-data
ved hjelp av pandas og pandas-ta. Helt lokal beregning, ingen API-kall.
"""

import pandas as pd
import pandas_ta as ta


def candles_to_dataframe(candles: list[dict]) -> pd.DataFrame:
    """Konverter en liste med OHLCV-dicts til en pandas DataFrame."""
    df = pd.DataFrame(candles)
    df["open_time"] = pd.to_datetime(df["open_time"], unit="ms")
    df = df.set_index("open_time")
    return df


def calculate_rsi(df: pd.DataFrame, length: int = 14) -> pd.Series:
    """Relative Strength Index med standard 14-perioders vindu."""
    return ta.rsi(df["close"], length=length)


def calculate_macd(df: pd.DataFrame) -> pd.DataFrame:
    """MACD (12, 26, 9). Returnerer DataFrame med MACD, histogram, signal."""
    return ta.macd(df["close"], fast=12, slow=26, signal=9)


def calculate_sma(df: pd.DataFrame, length: int = 50) -> pd.Series:
    """Simple Moving Average for gitt lengde."""
    return ta.sma(df["close"], length=length)


def detect_signals(rsi_val: float | None, macd_hist: float | None,
                   sma50: float | None, sma200: float | None,
                   current_price: float | None) -> list[str]:
    """
    Generer tekstlige signaler basert på indikatorverdier.
    Returnerer en liste med signal-strenger (f.eks. 'RSI Oversold').
    """
    signals = []
    if rsi_val is not None:
        if rsi_val < 30:
            signals.append("RSI Oversold (<30)")
        elif rsi_val > 70:
            signals.append("RSI Overbought (>70)")

    if macd_hist is not None:
        if macd_hist > 0:
            signals.append("MACD Bullish")
        else:
            signals.append("MACD Bearish")

    if sma50 is not None and sma200 is not None:
        if sma50 > sma200:
            signals.append("Golden Cross (SMA50 > SMA200)")
        else:
            signals.append("Death Cross (SMA50 < SMA200)")

    if current_price is not None and sma50 is not None:
        if current_price > sma50:
            signals.append("Pris over SMA50")
        else:
            signals.append("Pris under SMA50")

    return signals


def calculate_all_indicators(ohlcv_data: dict) -> dict:
    """
    Hovedfunksjon: Ta inn OHLCV-dict {SYMBOL: [candles]} og returner
    indikatorer for hvert symbol.
    """
    results = {}

    for symbol, candles in ohlcv_data.items():
        if not candles or len(candles) < 50:
            print(f"  ⚠ For lite data for {symbol} ({len(candles)} stk), skipper.")
            results[symbol] = {"error": "Utilstrekkelig data"}
            continue

        df = candles_to_dataframe(candles)

        # Beregn indikatorer
        rsi = calculate_rsi(df)
        macd = calculate_macd(df)
        sma50 = calculate_sma(df, 50)
        sma200 = calculate_sma(df, 200)

        # Hent siste verdier
        current_price = float(df["close"].iloc[-1])
        rsi_val = float(rsi.iloc[-1]) if rsi is not None and not rsi.empty else None
        sma50_val = float(sma50.iloc[-1]) if sma50 is not None and not sma50.empty else None
        sma200_val = float(sma200.iloc[-1]) if sma200 is not None and not sma200.empty else None

        # MACD-verdier
        macd_val = None
        macd_signal = None
        macd_hist_val = None
        if macd is not None and not macd.empty:
            cols = macd.columns
            macd_val = float(macd[cols[0]].iloc[-1]) if not pd.isna(macd[cols[0]].iloc[-1]) else None
            macd_signal = float(macd[cols[1]].iloc[-1]) if not pd.isna(macd[cols[1]].iloc[-1]) else None
            macd_hist_val = float(macd[cols[2]].iloc[-1]) if not pd.isna(macd[cols[2]].iloc[-1]) else None

        # Generer signaler
        signals = detect_signals(rsi_val, macd_hist_val, sma50_val, sma200_val, current_price)

        results[symbol] = {
            "current_price": current_price,
            "rsi_14": round(rsi_val, 2) if rsi_val else None,
            "macd": round(macd_val, 4) if macd_val else None,
            "macd_signal": round(macd_signal, 4) if macd_signal else None,
            "macd_histogram": round(macd_hist_val, 4) if macd_hist_val else None,
            "sma_50": round(sma50_val, 2) if sma50_val else None,
            "sma_200": round(sma200_val, 2) if sma200_val else None,
            "signals": signals,
        }
        print(f"  ✅ {symbol}: RSI={results[symbol]['rsi_14']}, "
              f"Signaler={signals}")

    return results


if __name__ == "__main__":
    # Quick test med dummy-data
    import json
    print("Denne modulen forventer OHLCV-data fra fetch_market_data.py")
    print("Kjør main.py for fullstendig pipeline.")
