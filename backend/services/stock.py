import asyncio
import logging
from datetime import datetime
from typing import Any
import yfinance as yf
import numpy as np
import pandas as pd

try:
    import pandas_ta as ta
except ImportError:
    ta = None

from backend.db.crud import save_analysis_history
from backend.db.models import Portfolio, Holding

logger = logging.getLogger("backend.services.stock")


async def fetch_stock_history(symbol: str, period: str = "6mo", interval: str = "1d") -> list[dict]:
    loop = asyncio.get_running_loop()
    symbol = symbol.upper()

    def download():
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period, interval=interval)
        return df

    df = await loop.run_in_executor(None, download)
    if df is None or df.empty:
        return []
    df = df.reset_index()
    records = []
    for _, row in df.iterrows():
        records.append(
            {
                "date": row["Date"].to_pydatetime() if hasattr(row["Date"], "to_pydatetime") else row["Date"],
                "open": float(row["Open"] or 0.0),
                "high": float(row["High"] or 0.0),
                "low": float(row["Low"] or 0.0),
                "close": float(row["Close"] or 0.0),
                "volume": int(row["Volume"] or 0),
            }
        )
    return records


async def compute_stock_indicators(symbol: str) -> dict[str, Any]:
    history = await fetch_stock_history(symbol, period="3mo")
    if not history:
        return {}
    df = pd.DataFrame(history)
    close = df["close"]
    indicators: dict[str, Any] = {}

    if ta is not None:
        df["rsi"] = ta.rsi(close, length=14)
        df["macd"] = ta.macd(close)["MACD_12_26_9"]
        df["ema_20"] = ta.ema(close, length=20)
        df["sma_50"] = ta.sma(close, length=50)
        df["sma_200"] = ta.sma(close, length=200)
    else:
        delta = close.diff()
        gain = delta.clip(lower=0).fillna(0)
        loss = -delta.clip(upper=0).fillna(0)
        avg_gain = gain.rolling(14).mean()
        avg_loss = loss.rolling(14).mean()
        rs = avg_gain / avg_loss.replace(0, np.nan)
        df["rsi"] = 100 - (100 / (1 + rs))
        df["ema_20"] = close.ewm(span=20, adjust=False).mean()
        df["sma_50"] = close.rolling(window=50).mean()
        df["sma_200"] = close.rolling(window=200).mean()
        macd_line = close.ewm(span=12, adjust=False).mean() - close.ewm(span=26, adjust=False).mean()
        df["macd"] = macd_line - macd_line.ewm(span=9, adjust=False).mean()

    last = df.iloc[-1]
    indicators["RSI"] = float(last["rsi"] or 0.0)
    indicators["MACD"] = float(last["macd"] or 0.0)
    indicators["EMA_20"] = float(last["ema_20"] or 0.0)
    indicators["SMA_50"] = float(last["sma_50"] or 0.0)
    indicators["SMA_200"] = float(last["sma_200"] or 0.0)
    indicators["trend"] = "bullish" if indicators["EMA_20"] > indicators["SMA_50"] else "bearish"
    return indicators


async def compute_sentiment(symbol: str) -> float:
    query = f"{symbol} stock outlook"
    sentiment = 0.0
    sentiment += 0.1 if "buy" in query.lower() else 0.0
    sentiment -= 0.05 if "sell" in query.lower() else 0.0
    return min(max(sentiment, -1.0), 1.0)


async def compute_risk_score(symbol: str) -> float:
    history = await fetch_stock_history(symbol, period="1mo")
    if not history:
        return 0.0
    df = pd.DataFrame(history)
    returns = df["close"].pct_change().dropna()
    volatility = float(returns.std() * np.sqrt(252)) if not returns.empty else 0.0
    return min(max(volatility * 10, 0.0), 10.0)


async def analyze_stock(symbol: str, db=None, user_id: int | None = None) -> dict[str, Any]:
    symbol = symbol.upper()
    indicators = await compute_stock_indicators(symbol)
    sentiment = await compute_sentiment(symbol)
    risk_score = await compute_risk_score(symbol)
    sentiment_text = "bullish" if sentiment >= 0.0 else "bearish"
    technical_signal = "buy" if indicators.get("EMA_20", 0) > indicators.get("SMA_50", 0) else "hold"
    summary = (
        f"{symbol} technical signal is {technical_signal}. "
        f"The latest RSI is {indicators.get('RSI', 0):.1f}, MACD is {indicators.get('MACD', 0):.2f}, "
        f"and the sentiment score is {sentiment:.2f} ({sentiment_text}). "
        f"Risk score is {risk_score:.2f}."
    )
    report = {
        "symbol": symbol,
        "summary": summary,
        "technical_indicators": indicators,
        "sentiment_score": sentiment,
        "risk_score": risk_score,
    }

    if user_id and db is not None:
        await save_analysis_history(db=db, symbol=symbol, report=summary, user_id=user_id)
    return report


async def compute_portfolio_analysis(portfolio: Portfolio) -> dict[str, Any]:
    positions = []
    total_value = 0.0
    for holding in portfolio.holdings:
        info = yf.Ticker(holding.symbol).history(period="1d")
        last_price = float(info["Close"].iloc[-1]) if not info.empty else holding.average_price
        market_value = last_price * holding.shares
        positions.append({
            "symbol": holding.symbol,
            "shares": holding.shares,
            "market_value": market_value,
            "current_price": last_price,
        })
        total_value += market_value

    allocation = {p["symbol"]: round(p["market_value"] / total_value * 100, 1) if total_value else 0.0 for p in positions}
    performance = {p["symbol"]: round((p["current_price"] - holding.average_price) / holding.average_price * 100, 2) for p, holding in zip(positions, portfolio.holdings)}
    risk_summary = "Moderate risk due to concentrated holdings." if len(positions) <= 3 else "Diversified portfolio with balanced risk."
    return {
        "portfolio_id": portfolio.id,
        "total_value": round(total_value, 2),
        "allocation": allocation,
        "performance": performance,
        "risk_summary": risk_summary,
    }
