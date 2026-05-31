from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class StockHistoryPoint(BaseModel):
    date: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int


class IndicatorPoint(BaseModel):
    date: datetime
    value: float


class StockAnalysisReport(BaseModel):
    symbol: str
    summary: str
    technical_indicators: dict
    sentiment_score: float
    risk_score: float


class StockHistoryResponse(BaseModel):
    symbol: str
    history: List[StockHistoryPoint]


class IndicatorsResponse(BaseModel):
    symbol: str
    indicators: dict


class StockAnalysisResponse(BaseModel):
    report: StockAnalysisReport
