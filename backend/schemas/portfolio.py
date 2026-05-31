from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class HoldingCreate(BaseModel):
    symbol: str
    shares: float
    average_price: float


class HoldingResponse(HoldingCreate):
    id: int
    portfolio_id: int
    created_at: datetime

    class Config:
        orm_mode = True


class PortfolioCreate(BaseModel):
    name: str


class PortfolioResponse(BaseModel):
    id: int
    name: str
    user_id: int
    created_at: datetime
    holdings: List[HoldingResponse] = []

    class Config:
        orm_mode = True


class PortfolioAnalysis(BaseModel):
    portfolio_id: int
    total_value: float
    allocation: dict
    performance: dict
    risk_summary: str
