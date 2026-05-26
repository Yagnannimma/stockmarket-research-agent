# Stock Market Agent

A minimal agentic stock market platform with a FastAPI backend, Streamlit UI, AI service stubs, and PostgreSQL support.

## Features

- JWT authentication with signup and login
- Stock history, technical indicators, and AI stock analysis
- Portfolio creation, holdings management, and portfolio analysis
- Agent workflow orchestration with planner, sentiment, risk, and critic logging
- Streamlit pages for dashboard, stock analysis, portfolio, and agent reasoning
- Docker Compose configuration for backend, AI service, Streamlit UI, and PostgreSQL

## Repository structure

- `backend/` — FastAPI backend application
- `streamlit_ui/` — Streamlit user interface
- `python_services/` — AI services modules and lightweight AI API
- `infrastructure/docker/` — Dockerfiles for each service
- `tests/` — unit tests
- `docker-compose.yml` — orchestration for local development

## Quick start

1. Copy `.env.example` to `.env` and update values.
2. Build and run with Docker Compose:

```bash
docker compose up --build
```

3. Open the Streamlit UI:

```text
http://localhost:8501
```

4. The backend API is available at:

```text
http://localhost:8000/api
```

## API endpoints

- `POST /api/auth/signup`
- `POST /api/auth/login`
- `GET /api/stock/history/{symbol}`
- `GET /api/stock/indicators/{symbol}`
- `GET /api/stock/analyze/{symbol}`
- `POST /api/portfolio/create`
- `POST /api/portfolio/{portfolio_id}/add`
- `DELETE /api/portfolio/{portfolio_id}/remove/{holding_id}`
- `GET /api/portfolio/{portfolio_id}/analyze`
- `POST /api/agent/run`
- `GET /api/agent/status/{workflow_id}`
- `GET /api/agent/logs/{workflow_id}`

## Testing

Run unit tests with:

```bash
pytest
```
