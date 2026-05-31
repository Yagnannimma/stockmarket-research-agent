from fastapi import FastAPI
from pydantic import BaseModel
from python_services.ai_engine.technical_analysis import compute_technical_indicators
from python_services.sentiment_analysis.sentiment import analyze_financial_sentiment
from python_services.forecasting.forecast import forecast_price
from python_services.embeddings.embeddings import create_text_embedding
import yfinance as yf

app = FastAPI(title="AI Service", version="0.1.0")


class AnalyzeRequest(BaseModel):
    symbol: str
    text: str | None = None


class AnalyzeResponse(BaseModel):
    symbol: str
    technical: dict
    sentiment: dict
    forecast: dict
    embedding: list[float]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(payload: AnalyzeRequest):
    ticker = yf.Ticker(payload.symbol.upper())
    df = ticker.history(period="3mo")
    close = df["Close"] if "Close" in df else []
    technical = compute_technical_indicators(close) if not close.empty else {}
    sentiment = analyze_financial_sentiment(payload.text or payload.symbol)
    forecast = forecast_price(payload.symbol)
    embedding = create_text_embedding(payload.text or payload.symbol)
    return AnalyzeResponse(
        symbol=payload.symbol.upper(),
        technical=technical,
        sentiment=sentiment,
        forecast=forecast,
        embedding=embedding,
    )
