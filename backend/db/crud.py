from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from backend.db.models import User, Portfolio, Holding, Watchlist, AnalysisHistory, AgentLog
from backend.core.security import hash_password


async def get_user_by_email(db: AsyncSession, email: str):
    result = await db.execute(select(User).filter(User.email == email))
    return result.scalars().first()


async def get_user_by_id(db: AsyncSession, user_id: int):
    result = await db.execute(select(User).filter(User.id == user_id))
    return result.scalars().first()


async def create_user(db: AsyncSession, email: str, password: str, full_name: str | None = None):
    user = User(email=email, hashed_password=hash_password(password), full_name=full_name)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def create_portfolio(db: AsyncSession, user_id: int, name: str):
    portfolio = Portfolio(name=name, user_id=user_id)
    db.add(portfolio)
    await db.commit()
    await db.refresh(portfolio)
    return portfolio


async def get_portfolio_by_id(db: AsyncSession, portfolio_id: int):
    result = await db.execute(select(Portfolio).filter(Portfolio.id == portfolio_id))
    return result.scalars().first()


async def get_portfolios_for_user(db: AsyncSession, user_id: int):
    result = await db.execute(select(Portfolio).filter(Portfolio.user_id == user_id))
    return result.scalars().all()


async def add_holding(db: AsyncSession, portfolio_id: int, symbol: str, shares: float, average_price: float):
    holding = Holding(portfolio_id=portfolio_id, symbol=symbol.upper(), shares=shares, average_price=average_price)
    db.add(holding)
    await db.commit()
    await db.refresh(holding)
    return holding


async def remove_holding(db: AsyncSession, holding_id: int):
    await db.execute(delete(Holding).where(Holding.id == holding_id))
    await db.commit()


async def save_analysis_history(db: AsyncSession, symbol: str, report: str, user_id: int | None = None):
    history = AnalysisHistory(symbol=symbol.upper(), report=report, user_id=user_id)
    db.add(history)
    await db.commit()
    await db.refresh(history)
    return history


async def create_agent_log(db: AsyncSession, workflow_id: str, agent_name: str, status: str, result: str | None = None):
    log = AgentLog(workflow_id=workflow_id, agent_name=agent_name, status=status, result=result)
    db.add(log)
    await db.commit()
    await db.refresh(log)
    return log


async def get_agent_logs(db: AsyncSession, workflow_id: str):
    result = await db.execute(select(AgentLog).filter(AgentLog.workflow_id == workflow_id).order_by(AgentLog.created_at.asc()))
    return result.scalars().all()
