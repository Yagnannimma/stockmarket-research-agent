from typing import Dict, Any


def analyze_financial_sentiment(text: str) -> Dict[str, Any]:
    """
    Analyze sentiment of financial text.
    Keyword-based sentiment analysis for MVP.
    """
    text_lower = text.lower()
    
    bullish_keywords = ["buy", "strong", "bullish", "growth", "gain", "profit", "outperform", "upgrade", "positive", "bull"]
    bearish_keywords = ["sell", "weak", "bearish", "decline", "loss", "downgrade", "negative", "downtrend", "bear"]
    
    bullish_count = sum(1 for word in bullish_keywords if word in text_lower)
    bearish_count = sum(1 for word in bearish_keywords if word in text_lower)
    
    score = (bullish_count - bearish_count) / max(len(text.split()), 1)
    score = min(max(score, -1.0), 1.0)
    
    if score > 0.2:
        label = "bullish"
    elif score < -0.2:
        label = "bearish"
    else:
        label = "neutral"
    
    return {
        "score": float(score),
        "label": label,
        "bullish_signals": bullish_count,
        "bearish_signals": bearish_count,
    }
