# Setup Guide

## Prerequisites

- Docker and Docker Compose
- Python 3.12 for local development
- PostgreSQL (optional, Docker Compose includes one)

## Local development

1. Copy `.env.example` to `.env` and adjust values.
2. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

3. Run the backend locally:

```bash
uvicorn backend.app:app --reload
```

4. Run the Streamlit UI locally:

```bash
streamlit run streamlit_ui/app.py
```

5. Start the AI service locally:

```bash
uvicorn python_services.app:app --reload --port 9000
```

## Docker Compose

Start the full stack:

```bash
docker compose up --build
```

Stop the stack:

```bash
docker compose down
```
