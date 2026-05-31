from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api.routes import auth, stock, portfolio, agent
from backend.core.config import get_settings
from backend.db.session import async_engine
from backend.db.models import Base
from backend.services.ai_client import ai_client

settings = get_settings()
app = FastAPI(
    title="Stock Market Agent API",
    description="Backend API for stock analysis, portfolio management, workflow orchestration, and AI agent coordination.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[str(origin) for origin in settings.cors_origins],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(stock.router, prefix="/api/stock", tags=["stock"])
app.include_router(portfolio.router, prefix="/api/portfolio", tags=["portfolio"])
app.include_router(agent.router, prefix="/api/agent", tags=["agent"])


@app.on_event("startup")
async def on_startup():
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await ai_client.initialize()


@app.on_event("shutdown")
async def on_shutdown():
    await ai_client.close()


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "stock-market-agent-backend"}
