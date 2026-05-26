import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from backend.app import app
from backend.db.models import Base
from backend.api.dependencies import get_db

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture
async def async_engine():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False, future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.fixture
async def db_session(async_engine):
    AsyncSessionLocal = sessionmaker(bind=async_engine, class_=AsyncSession, expire_on_commit=False)
    async with AsyncSessionLocal() as session:
        yield session


@pytest.fixture
def override_get_db(db_session):
    def _get_db():
        return db_session
    return _get_db


@pytest.fixture
async def client(override_get_db):
    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_signup_success(client):
    response = await client.post(
        "/api/auth/signup",
        json={"email": "test@example.com", "password": "securepass", "full_name": "Test User"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["full_name"] == "Test User"
    assert "id" in data


@pytest.mark.asyncio
async def test_signup_duplicate_email(client):
    await client.post(
        "/api/auth/signup",
        json={"email": "test@example.com", "password": "securepass", "full_name": "Test User"},
    )
    response = await client.post(
        "/api/auth/signup",
        json={"email": "test@example.com", "password": "securepass", "full_name": "Another User"},
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_login_success(client):
    await client.post(
        "/api/auth/signup",
        json={"email": "test@example.com", "password": "securepass"},
    )
    response = await client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "securepass"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_invalid_credentials(client):
    await client.post(
        "/api/auth/signup",
        json={"email": "test@example.com", "password": "securepass"},
    )
    response = await client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "wrongpass"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_stock_history_unauthorized(client):
    response = await client.get("/api/stock/history/AAPL")
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_stock_history_with_token(client):
    signup_response = await client.post(
        "/api/auth/signup",
        json={"email": "test@example.com", "password": "securepass"},
    )
    login_response = await client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "securepass"},
    )
    token = login_response.json()["access_token"]
    response = await client.get(
        "/api/stock/history/AAPL",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "AAPL"
    assert "history" in data


@pytest.mark.asyncio
async def test_stock_indicators_with_token(client):
    signup_response = await client.post(
        "/api/auth/signup",
        json={"email": "test@example.com", "password": "securepass"},
    )
    login_response = await client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "securepass"},
    )
    token = login_response.json()["access_token"]
    response = await client.get(
        "/api/stock/indicators/AAPL",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "AAPL"
    assert "indicators" in data


@pytest.mark.asyncio
async def test_stock_analyze_with_token(client):
    signup_response = await client.post(
        "/api/auth/signup",
        json={"email": "test@example.com", "password": "securepass"},
    )
    login_response = await client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "securepass"},
    )
    token = login_response.json()["access_token"]
    response = await client.get(
        "/api/stock/analyze/AAPL",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "report" in data
    assert data["report"]["symbol"] == "AAPL"
    assert "technical_indicators" in data["report"]


@pytest.mark.asyncio
async def test_portfolio_create(client):
    signup_response = await client.post(
        "/api/auth/signup",
        json={"email": "test@example.com", "password": "securepass"},
    )
    login_response = await client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "securepass"},
    )
    token = login_response.json()["access_token"]
    response = await client.post(
        "/api/portfolio/create",
        json={"name": "My Portfolio"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "My Portfolio"
    assert data["user_id"] == 1


@pytest.mark.asyncio
async def test_portfolio_add_holding(client):
    signup_response = await client.post(
        "/api/auth/signup",
        json={"email": "test@example.com", "password": "securepass"},
    )
    login_response = await client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "securepass"},
    )
    token = login_response.json()["access_token"]
    portfolio_response = await client.post(
        "/api/portfolio/create",
        json={"name": "My Portfolio"},
        headers={"Authorization": f"Bearer {token}"},
    )
    portfolio_id = portfolio_response.json()["id"]
    response = await client.post(
        f"/api/portfolio/{portfolio_id}/add",
        json={"symbol": "AAPL", "shares": 10.0, "average_price": 150.0},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["holdings"]) == 1
    assert data["holdings"][0]["symbol"] == "AAPL"


@pytest.mark.asyncio
async def test_portfolio_list(client):
    signup_response = await client.post(
        "/api/auth/signup",
        json={"email": "test@example.com", "password": "securepass"},
    )
    login_response = await client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "securepass"},
    )
    token = login_response.json()["access_token"]
    await client.post(
        "/api/portfolio/create",
        json={"name": "Portfolio 1"},
        headers={"Authorization": f"Bearer {token}"},
    )
    await client.post(
        "/api/portfolio/create",
        json={"name": "Portfolio 2"},
        headers={"Authorization": f"Bearer {token}"},
    )
    response = await client.get(
        "/api/portfolio/list",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["name"] == "Portfolio 1"
    assert data[1]["name"] == "Portfolio 2"


@pytest.mark.asyncio
async def test_agent_run_workflow(client):
    signup_response = await client.post(
        "/api/auth/signup",
        json={"email": "test@example.com", "password": "securepass"},
    )
    login_response = await client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "securepass"},
    )
    token = login_response.json()["access_token"]
    response = await client.post(
        "/api/agent/run",
        json={"symbol": "AAPL", "query": "Is this a good buy?"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "workflow_id" in data
    assert "status" in data
    assert data["status"] in ["started", "completed", "failed"]


@pytest.mark.asyncio
async def test_agent_status(client):
    signup_response = await client.post(
        "/api/auth/signup",
        json={"email": "test@example.com", "password": "securepass"},
    )
    login_response = await client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "securepass"},
    )
    token = login_response.json()["access_token"]
    run_response = await client.post(
        "/api/agent/run",
        json={"symbol": "AAPL", "query": "Is this a good buy?"},
        headers={"Authorization": f"Bearer {token}"},
    )
    workflow_id = run_response.json()["workflow_id"]
    status_response = await client.get(
        f"/api/agent/status/{workflow_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert status_response.status_code == 200
    data = status_response.json()
    assert data["workflow_id"] == workflow_id
    assert "status" in data


@pytest.mark.asyncio
async def test_agent_logs(client):
    signup_response = await client.post(
        "/api/auth/signup",
        json={"email": "test@example.com", "password": "securepass"},
    )
    login_response = await client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "securepass"},
    )
    token = login_response.json()["access_token"]
    run_response = await client.post(
        "/api/agent/run",
        json={"symbol": "AAPL", "query": "Is this a good buy?"},
        headers={"Authorization": f"Bearer {token}"},
    )
    workflow_id = run_response.json()["workflow_id"]
    logs_response = await client.get(
        f"/api/agent/logs/{workflow_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert logs_response.status_code == 200
    data = logs_response.json()
    assert isinstance(data, list)
    assert len(data) > 0
