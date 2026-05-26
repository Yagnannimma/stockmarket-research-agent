import aiohttp
import logging
from typing import Dict, Any, Optional
from backend.core.config import get_settings

logger = logging.getLogger("backend.services.ai_client")
settings = get_settings()


class AIServiceClient:
    def __init__(self, base_url: str = "http://localhost:9000"):
        self.base_url = base_url
        self.session: Optional[aiohttp.ClientSession] = None

    async def initialize(self):
        self.session = aiohttp.ClientSession()

    async def close(self):
        if self.session:
            await self.session.close()

    async def analyze_stock(self, symbol: str, text: str = "") -> Dict[str, Any]:
        """Call AI service to analyze a stock."""
        if not self.session:
            await self.initialize()

        try:
            url = f"{self.base_url}/analyze"
            payload = {"symbol": symbol, "text": text or symbol}
            async with self.session.post(url, json=payload, timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    logger.error(f"AI service error {response.status}: {await response.text()}")
                    return {
                        "symbol": symbol,
                        "technical": {},
                        "sentiment": {"score": 0.0, "label": "neutral"},
                        "forecast": {"forecast": "Unable to fetch forecast"},
                        "embedding": [],
                    }
        except Exception as exc:
            logger.exception(f"Error calling AI service: {exc}")
            return {
                "symbol": symbol,
                "technical": {},
                "sentiment": {"score": 0.0, "label": "neutral"},
                "forecast": {"forecast": "Unable to fetch forecast"},
                "embedding": [],
            }

    async def health_check(self) -> bool:
        """Check if AI service is healthy."""
        if not self.session:
            await self.initialize()

        try:
            url = f"{self.base_url}/health"
            async with self.session.get(url, timeout=aiohttp.ClientTimeout(total=5)) as response:
                return response.status == 200
        except Exception as exc:
            logger.error(f"AI service health check failed: {exc}")
            return False


ai_client = AIServiceClient()
