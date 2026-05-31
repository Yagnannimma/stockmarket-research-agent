import pytest
from backend.services.ai_client import AIServiceClient
from python_services.sentiment_analysis.sentiment import analyze_financial_sentiment
from python_services.ai_engine.technical_analysis import compute_technical_indicators
import pandas as pd


@pytest.mark.asyncio
async def test_ai_client_initialization():
    client = AIServiceClient("http://localhost:9000")
    await client.initialize()
    assert client.session is not None
    await client.close()


@pytest.mark.asyncio
async def test_ai_client_analyze_stock_fallback():
    """Test that AI client returns fallback response when service is unavailable."""
    client = AIServiceClient("http://localhost:9999")
    response = await client.analyze_stock("AAPL", "Is this a good buy?")
    assert response["symbol"] == "AAPL"
    assert "technical" in response
    assert "sentiment" in response
    assert "forecast" in response
    await client.close()


def test_sentiment_analysis_bullish():
    result = analyze_financial_sentiment("This stock is a strong buy with bullish outlook and positive growth")
    assert result["score"] > 0
    assert result["label"] == "bullish"
    assert result["bullish_signals"] > 0


def test_sentiment_analysis_bearish():
    result = analyze_financial_sentiment("This stock has bearish pressure and should be sold immediately")
    assert result["score"] < 0
    assert result["label"] == "bearish"
    assert result["bearish_signals"] > 0


def test_sentiment_analysis_neutral():
    result = analyze_financial_sentiment("The stock is trading today")
    assert -0.2 <= result["score"] <= 0.2
    assert result["label"] == "neutral"


def test_technical_indicators_basic():
    prices = pd.Series([100, 102, 101, 103, 105, 104, 106, 107, 108, 110])
    indicators = compute_technical_indicators(prices)
    assert "sma_20" in indicators
    assert "ema_20" in indicators
    assert "latest_price" in indicators
    assert "volatility" in indicators
    assert indicators["latest_price"] == 110.0


def test_technical_indicators_empty():
    prices = pd.Series([])
    indicators = compute_technical_indicators(prices)
    assert indicators["sma_20"] == 0.0
    assert indicators["ema_20"] == 0.0
    assert indicators["latest_price"] == 0.0
    assert indicators["volatility"] == 0.0
