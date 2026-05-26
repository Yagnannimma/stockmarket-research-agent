from typing import Dict


def forecast_price(symbol: str) -> Dict[str, str]:
    return {
        "symbol": symbol.upper(),
        "forecast": "The model suggests a moderate upward trend over the next 30 days.",
    }
