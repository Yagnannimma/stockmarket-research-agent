from backend.core.security import create_access_token, decode_access_token
from python_services.embeddings.embeddings import create_text_embedding
from python_services.sentiment_analysis.sentiment import analyze_financial_sentiment


def test_jwt_roundtrip():
    token = create_access_token(subject="test@example.com")
    assert token is not None
    assert decode_access_token(token) == "test@example.com"


def test_embedding_length():
    embedding = create_text_embedding("TEST")
    assert isinstance(embedding, list)
    assert all(isinstance(value, float) for value in embedding)


def test_sentiment_analysis_bullish():
    result = analyze_financial_sentiment("Strong buy recommendation for growth stocks")
    assert result["score"] > 0


def test_sentiment_analysis_bearish():
    result = analyze_financial_sentiment("Bearish outlook with sell pressure")
    assert result["score"] < 0
