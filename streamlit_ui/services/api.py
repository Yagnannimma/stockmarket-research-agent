import requests
from typing import Any

BASE_URL = "http://localhost:8000/api"


def _headers(token: str | None = None) -> dict[str, str]:
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def login(email: str, password: str) -> dict[str, Any]:
    response = requests.post(f"{BASE_URL}/auth/login", json={"email": email, "password": password})
    response.raise_for_status()
    return response.json()


def signup(email: str, password: str, full_name: str | None = None) -> dict[str, Any]:
    response = requests.post(
        f"{BASE_URL}/auth/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    response.raise_for_status()
    return response.json()


def get_stock_history(symbol: str, token: str) -> dict[str, Any]:
    response = requests.get(f"{BASE_URL}/stock/history/{symbol}", headers=_headers(token))
    response.raise_for_status()
    return response.json()


def get_stock_indicators(symbol: str, token: str) -> dict[str, Any]:
    response = requests.get(f"{BASE_URL}/stock/indicators/{symbol}", headers=_headers(token))
    response.raise_for_status()
    return response.json()


def get_stock_analysis(symbol: str, token: str) -> dict[str, Any]:
    response = requests.get(f"{BASE_URL}/stock/analyze/{symbol}", headers=_headers(token))
    response.raise_for_status()
    return response.json()


def create_portfolio(name: str, token: str) -> dict[str, Any]:
    response = requests.post(f"{BASE_URL}/portfolio/create", json={"name": name}, headers=_headers(token))
    response.raise_for_status()
    return response.json()


def list_portfolios(token: str) -> dict[str, Any]:
    response = requests.get(f"{BASE_URL}/portfolio/list", headers=_headers(token))
    response.raise_for_status()
    return response.json()


def add_holding(portfolio_id: int, symbol: str, shares: float, average_price: float, token: str) -> dict[str, Any]:
    response = requests.post(
        f"{BASE_URL}/portfolio/{portfolio_id}/add",
        json={"symbol": symbol, "shares": shares, "average_price": average_price},
        headers=_headers(token),
    )
    response.raise_for_status()
    return response.json()


def analyze_portfolio(portfolio_id: int, token: str) -> dict[str, Any]:
    response = requests.get(f"{BASE_URL}/portfolio/{portfolio_id}/analyze", headers=_headers(token))
    response.raise_for_status()
    return response.json()


def run_agent(symbol: str, query: str | None, token: str) -> dict[str, Any]:
    response = requests.post(
        f"{BASE_URL}/agent/run",
        json={"symbol": symbol, "query": query},
        headers=_headers(token),
    )
    response.raise_for_status()
    return response.json()


def get_agent_status(workflow_id: str, token: str) -> dict[str, Any]:
    response = requests.get(f"{BASE_URL}/agent/status/{workflow_id}", headers=_headers(token))
    response.raise_for_status()
    return response.json()


def get_agent_logs(workflow_id: str, token: str) -> dict[str, Any]:
    response = requests.get(f"{BASE_URL}/agent/logs/{workflow_id}", headers=_headers(token))
    response.raise_for_status()
    return response.json()
