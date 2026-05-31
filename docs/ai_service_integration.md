# AI Service Integration Guide

## Architecture

The Stock Market Agent integrates an AI service into the backend workflow orchestration for comprehensive stock analysis. The workflow coordinates multiple agents to analyze stocks from technical, sentiment, forecast, and risk perspectives.

## Components

### 1. AI Service (`python_services/app.py`)

A lightweight FastAPI service that provides:

- **Technical Analysis**: Computes moving averages, volatility, and trend indicators
- **Sentiment Analysis**: Analyzes financial text for bullish/bearish signals  
- **Price Forecasting**: Generates price movement forecasts
- **Text Embeddings**: Creates embeddings for text-based analysis

**Endpoints:**
- `GET /health` - Service health check
- `POST /analyze` - Comprehensive stock analysis

**Request:**
```json
{
  "symbol": "AAPL",
  "text": "Optional query or context"
}
```

**Response:**
```json
{
  "symbol": "AAPL",
  "technical": {
    "sma_20": 150.5,
    "ema_20": 151.2,
    "latest_price": 152.1,
    "volatility": 0.25
  },
  "sentiment": {
    "score": 0.45,
    "label": "bullish",
    "bullish_signals": 3,
    "bearish_signals": 1
  },
  "forecast": {
    "forecast": "Moderate upward trend expected over 30 days"
  },
  "embedding": [...]
}
```

### 2. AI Client (`backend/services/ai_client.py`)

The backend service uses an async HTTP client to communicate with the AI service:

```python
from backend.services.ai_client import ai_client

# Initialize on app startup
await ai_client.initialize()

# Analyze a stock
response = await ai_client.analyze_stock("AAPL", "Is this a buy?")

# Close on app shutdown
await ai_client.close()
```

**Features:**
- Async HTTP requests with timeout handling
- Automatic fallback responses when AI service is unavailable
- Comprehensive error logging

### 3. Agent Workflow (`backend/services/agent.py`)

The workflow orchestration calls the AI service to coordinate multi-agent analysis:

**Workflow Steps:**

1. **AI Service Call** - Fetches technical, sentiment, forecast, and embedding data
2. **Technical Analysis Agent** - Merges AI-generated technical indicators with local calculations
3. **Sentiment Analysis Agent** - Evaluates bullish/bearish signals and risk sentiment
4. **Forecast Agent** - Incorporates price movement predictions
5. **Risk Agent** - Assesses volatility and risk levels based on technical data
6. **Critic Agent** - Validates consistency and detects conflicting signals

**Conflict Detection:**
- Detects bullish technical signals conflicting with bearish sentiment
- Logs inconsistencies for trader review
- Provides confidence scoring on recommendations

## Workflow Execution

### Request Flow

```
User Request
    ↓
Backend API (`/api/agent/run`)
    ↓
Agent Workflow (run_agent_workflow)
    ↓
AI Service Call (analyze_stock)
    ↓
Technical → Sentiment → Forecast → Risk → Critic Agents
    ↓
Analysis Report + Agent Logs
    ↓
Save to Database
    ↓
Return workflow_id to User
```

### Response Flow

The backend stores detailed logs for each agent execution:

```python
{
  "workflow_id": "uuid-string",
  "agents": [
    {
      "name": "planner",
      "status": "started",
      "result": "Request: Evaluate this stock for conservative growth"
    },
    {
      "name": "ai_service_call",
      "status": "completed",
      "result": "AI service response with technical, sentiment, forecast..."
    },
    {
      "name": "technical_analysis",
      "status": "completed",
      "result": "Technical Analysis: RSI=65.2, MACD=2.15, Trend=bullish"
    },
    {
      "name": "sentiment_analysis",
      "status": "completed",
      "result": "Sentiment Analysis: Score=0.45 (bullish)"
    },
    {
      "name": "risk_analysis",
      "status": "completed",
      "result": "Risk Assessment: Volatility Score=0.25. Risk Level=Medium"
    },
    {
      "name": "critic",
      "status": "completed",
      "result": "Critic Review: Analysis consistency check performed. Confidence: High."
    }
  ]
}
```

## Local Development

### Start AI Service

```bash
uvicorn python_services.app:app --reload --port 9000
```

### Start Backend

```bash
uvicorn backend.app:app --reload --port 8000
```

The backend will automatically initialize the AI client on startup.

### Using Docker Compose

```bash
docker compose up --build
```

The services communicate via `http://ai_service:9000` (internal Docker network).

## Testing

### Run All Tests

```bash
pytest -v
```

### Run API Tests Only

```bash
pytest tests/test_api.py -v
```

### Run Integration Tests

```bash
pytest tests/test_integration.py -v
```

### Run Specific Test

```bash
pytest tests/test_api.py::test_agent_run_workflow -v
```

## Debugging

### Check AI Service Health

```python
from backend.services.ai_client import ai_client

healthy = await ai_client.health_check()
print(f"AI Service healthy: {healthy}")
```

### View Agent Logs

```bash
# In the Streamlit UI:
# Navigate to "Agent Reasoning" page → View workflow logs
# Or via API:

curl -X GET http://localhost:8000/api/agent/logs/{workflow_id} \
  -H "Authorization: Bearer {token}"
```

### Conflict Detection

The critic agent automatically detects and logs inconsistencies:

```
Critic Review: Analysis consistency check performed. 
Inconsistencies detected: Conflicting signals between sentiment and technical indicators. 
Confidence: High. Recommendation: Review technical and sentiment signals before decision.
```

## Configuration

AI service URL is configurable in `backend/core/config.py`:

```python
class Settings(BaseSettings):
    ai_service_url: str = "http://localhost:9000"
```

Override via environment variable:

```bash
export AI_SERVICE_URL="http://remote-ai:9000"
```

## Performance Considerations

- AI service calls are async and non-blocking
- Timeout is set to 30 seconds per request
- Fallback responses available if AI service is unavailable
- Agent workflow logs are persisted for audit trail
- Response caching can be added for identical queries

## Future Enhancements

1. **Response Caching**: Cache AI service responses for identical queries
2. **Agent Specialization**: Separate microservices for each agent type
3. **LangGraph Integration**: Use LangGraph for advanced workflow orchestration
4. **Real-time Updates**: WebSocket support for live agent execution tracking
5. **Model Versioning**: Support multiple AI models for comparison analysis
