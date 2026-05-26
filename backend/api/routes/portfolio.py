from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from backend.api.dependencies import get_db, get_current_active_user
from backend.db.crud import create_portfolio, get_portfolio_by_id, add_holding, remove_holding, get_portfolios_for_user
from backend.schemas.portfolio import PortfolioCreate, PortfolioResponse, HoldingCreate, PortfolioAnalysis
from backend.services.stock import compute_portfolio_analysis

router = APIRouter()


@router.post("/create", response_model=PortfolioResponse)
async def create_new_portfolio(payload: PortfolioCreate, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    portfolio = await create_portfolio(db, user_id=user.id, name=payload.name)
    return portfolio


@router.post("/{portfolio_id}/add", response_model=PortfolioResponse)
async def add_portfolio_holding(portfolio_id: int, payload: HoldingCreate, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    portfolio = await get_portfolio_by_id(db, portfolio_id)
    if portfolio is None or portfolio.user_id != user.id:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    await add_holding(db, portfolio_id=portfolio_id, symbol=payload.symbol, shares=payload.shares, average_price=payload.average_price)
    await db.refresh(portfolio)
    return portfolio


@router.delete("/{portfolio_id}/remove/{holding_id}", response_model=PortfolioResponse)
async def remove_portfolio_holding(portfolio_id: int, holding_id: int, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    portfolio = await get_portfolio_by_id(db, portfolio_id)
    if portfolio is None or portfolio.user_id != user.id:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    await remove_holding(db, holding_id)
    await db.refresh(portfolio)
    return portfolio


@router.get("/{portfolio_id}/analyze", response_model=PortfolioAnalysis)
async def analyze_portfolio(portfolio_id: int, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    portfolio = await get_portfolio_by_id(db, portfolio_id)
    if portfolio is None or portfolio.user_id != user.id:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    analysis = await compute_portfolio_analysis(portfolio)
    return analysis


@router.get("/list", response_model=list[PortfolioResponse])
async def list_portfolios(user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    portfolios = await get_portfolios_for_user(db, user_id=user.id)
    return portfolios
