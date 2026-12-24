from typing import List, Optional

from pydantic import BaseModel, Field
from typing_extensions import Literal


class MarketFactor(BaseModel):
    factor: str = Field(
        description="Name or a short description of the market factor influencing the coin "
        "eg:(ETF Approval, Trump truth social post)"
    )
    impact: str = Field(
        description="Explanation of how this factor affects the coin price or sentiments"
    )


class CryptoInsights(BaseModel):
    prediction: str = Field(
        description="specific prediction or insight about the coin's possible price movement"
    )
    confidence: int = Field(
        ...,
        ge=0,
        le=100,
        description="Confidence level (0-100) indicating how strongly the prediction is supported",
    )


class CoinMarketAnalysis(BaseModel):
    coin: str = Field(
        description="Cryptocurrency symbol or name being analyzed ex: (bitcoin, ethereum)"
    )
    summary: str = Field(
        description="A short paragraph describing the current state of the market for this coin"
    )
    sentiment: Literal["bullish", "bearish", "neutral"] = Field(
        description="Overall market sentiment for the coin"
    )
    key_factors: List[MarketFactor] = Field(
        description="List of major factors currently influencing the coin, limit 3"
    )
    insights: List[str] = Field(
        description="3 key insights and predictions with confidence score (0-100%)"
    )


class CryptoAnalysisResponse(BaseModel):
    analysis: List[CoinMarketAnalysis] = Field(
        description="List of crypto analysis for each cryptocurrency"
    )


class CryptoRequest(BaseModel):
    coin_list: List[str] = Field(min_length=1)
    vs_currency: str = Field(default="usd", description="Quote currency, e.g. usd, eur")
    provider: Literal["openai", "ollama"] = Field(
        default="openai", description="LLM provider to use for structured analysis"
    )
    model_name: Optional[str] = Field(
        default=None, description="Optional override for the LLM model name"
    )
