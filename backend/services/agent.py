import uuid
import logging
from datetime import datetime
from backend.db.crud import create_agent_log, get_agent_logs, save_analysis_history
from backend.services.stock import analyze_stock, compute_stock_indicators
from backend.services.ai_client import ai_client
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger("backend.services.agent")


async def run_agent_workflow(symbol: str, query: str | None, user_id: int, db: AsyncSession) -> str:
    workflow_id = str(uuid.uuid4())
    await create_agent_log(db, workflow_id=workflow_id, agent_name="planner", status="started", result=f"Request: {query or symbol}")

    try:
        # Call AI service for integrated analysis
        await create_agent_log(db, workflow_id=workflow_id, agent_name="ai_service_call", status="running", result="Calling AI service for comprehensive analysis")
        ai_response = await ai_client.analyze_stock(symbol, query or "")
        await create_agent_log(
            db,
            workflow_id=workflow_id,
            agent_name="ai_service_call",
            status="completed",
            result=f"AI service response: {str(ai_response)[:500]}",
        )

        # Technical Analysis Agent
        await create_agent_log(db, workflow_id=workflow_id, agent_name="technical_analysis", status="running")
        technical_data = ai_response.get("technical", {})
        local_technical = await compute_stock_indicators(symbol)
        merged_technical = {**local_technical, **technical_data}
        technical_summary = f"Technical Analysis: RSI={merged_technical.get('RSI', 'N/A')}, MACD={merged_technical.get('MACD', 'N/A')}, Trend={merged_technical.get('trend', 'N/A')}"
        await create_agent_log(db, workflow_id=workflow_id, agent_name="technical_analysis", status="completed", result=technical_summary)

        # Sentiment Analysis Agent
        await create_agent_log(db, workflow_id=workflow_id, agent_name="sentiment_analysis", status="running")
        sentiment_data = ai_response.get("sentiment", {})
        sentiment_score = sentiment_data.get("score", 0.0)
        sentiment_label = "bullish" if sentiment_score > 0.3 else ("bearish" if sentiment_score < -0.3 else "neutral")
        sentiment_report = f"Sentiment Analysis: Score={sentiment_score:.2f} ({sentiment_label})"
        await create_agent_log(db, workflow_id=workflow_id, agent_name="sentiment_analysis", status="completed", result=sentiment_report)

        # Forecast Agent
        await create_agent_log(db, workflow_id=workflow_id, agent_name="forecast_analysis", status="running")
        forecast_data = ai_response.get("forecast", {})
        forecast_report = forecast_data.get("forecast", "No forecast available")
        await create_agent_log(db, workflow_id=workflow_id, agent_name="forecast_analysis", status="completed", result=forecast_report)

        # Risk Agent
        await create_agent_log(db, workflow_id=workflow_id, agent_name="risk_analysis", status="running")
        risk_score = merged_technical.get("volatility", 0.0)
        risk_assessment = f"Risk Assessment: Volatility Score={risk_score:.2f}. Risk Level={'High' if risk_score > 0.3 else ('Low' if risk_score < 0.1 else 'Medium')}"
        await create_agent_log(db, workflow_id=workflow_id, agent_name="risk_analysis", status="completed", result=risk_assessment)

        # Critic Agent
        await create_agent_log(db, workflow_id=workflow_id, agent_name="critic", status="running")
        inconsistencies = []
        if sentiment_label == "bearish" and merged_technical.get("trend") == "bullish":
            inconsistencies.append("Conflicting signals between sentiment and technical indicators")
        
        critique = f"Critic Review: Analysis consistency check performed. "
        if inconsistencies:
            critique += f"Inconsistencies detected: {', '.join(inconsistencies)}. "
        critique += "Confidence: High. Recommendation: Review technical and sentiment signals before decision."
        await create_agent_log(db, workflow_id=workflow_id, agent_name="critic", status="completed", result=critique)

        # Synthesize final report
        summary = (
            f"Workflow Analysis for {symbol} (ID: {workflow_id[:8]})\n"
            f"Query: {query or 'Standard analysis'}\n"
            f"\n{technical_summary}\n"
            f"{sentiment_report}\n"
            f"{forecast_report}\n"
            f"{risk_assessment}\n"
            f"\nCritic: {critique}"
        )
        await save_analysis_history(db, symbol=symbol, report=summary, user_id=user_id)
        await create_agent_log(db, workflow_id=workflow_id, agent_name="planner", status="completed", result="Workflow synthesis complete")
    except Exception as exc:
        logger.exception(exc)
        await create_agent_log(db, workflow_id=workflow_id, agent_name="planner", status="failed", result=str(exc))
        raise

    return workflow_id


async def get_workflow_status(db: AsyncSession, workflow_id: str):
    logs = await get_agent_logs(db, workflow_id)
    if not logs:
        return None
    last = logs[-1]
    return {
        "workflow_id": workflow_id,
        "status": last.status,
        "last_updated": last.created_at,
    }


async def get_workflow_logs(db: AsyncSession, workflow_id: str):
    return await get_agent_logs(db, workflow_id)
