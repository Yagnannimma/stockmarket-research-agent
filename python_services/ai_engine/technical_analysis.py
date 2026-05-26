import pandas as pd
import numpy as np
from typing import Dict, Any


def compute_technical_indicators(price_series: pd.Series) -> Dict[str, Any]:
    if price_series.empty:
        return {"sma_20": 0.0, "ema_20": 0.0, "latest_price": 0.0, "volatility": 0.0}
    
    sma_20 = price_series.rolling(window=20).mean().iloc[-1]
    ema_20 = price_series.ewm(span=20, adjust=False).mean().iloc[-1]
    
    returns = price_series.pct_change().dropna()
    volatility = float(returns.std() * np.sqrt(252)) if not returns.empty else 0.0
    
    return {
        "sma_20": float(sma_20 or 0.0),
        "ema_20": float(ema_20 or 0.0),
        "latest_price": float(price_series.iloc[-1] if not price_series.empty else 0.0),
        "volatility": float(volatility),
    }
