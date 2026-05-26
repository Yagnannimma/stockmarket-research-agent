from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from backend.api.dependencies import get_db, get_current_active_user
from backend.services.stock import fetch_stock_history, compute_stock_indicators, analyze_stock
from backend.schemas.stock import StockHistoryResponse, IndicatorsResponse, StockAnalysisResponse
from backend.schemas.user import UserResponse

router = APIRouter()


@router.get("/history/{symbol}", response_model=StockHistoryResponse)
async def stock_history(symbol: str, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    history = await fetch_stock_history(symbol)
    if not history:
        raise HTTPException(status_code=404, detail="Stock history not found")
    return {"symbol": symbol.upper(), "history": history}


@router.get("/indicators/{symbol}", response_model=IndicatorsResponse)
async def stock_indicators(symbol: str, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    indicators = await compute_stock_indicators(symbol)
    if not indicators:
        raise HTTPException(status_code=404, detail="Indicators not available")
    return {"symbol": symbol.upper(), "indicators": indicators}


@router.get("/analyze/{symbol}", response_model=StockAnalysisResponse)
async def stock_analyze(symbol: str, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    report = await analyze_stock(symbol, db=db, user_id=user.id)
    if not report:
        raise HTTPException(status_code=500, detail="Unable to generate stock analysis")
    return {"report": report}
