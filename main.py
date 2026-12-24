# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
import json
import os
import time
from typing import Any, Dict, List, Optional, Tuple

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI

from crypto_models import CryptoAnalysisResponse, CryptoRequest

load_dotenv()

app = FastAPI(
    title="Crypto Analysis API",
    description="Real-time CoinGecko market intelligence + LangChain structured LLM analysis",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

COINGEKO_URL = os.getenv("COINGEKO_URL", "https://api.coingecko.com/api/v3/coins/markets")

# Simple in-memory TTL cache to protect CoinGecko free-tier rate limits during rapid UI interactions
_MARKET_CACHE: Dict[Tuple[str, str, bool], Tuple[float, List[Dict[str, Any]]]] = {}
CACHE_TTL_SECONDS = 30.0


async def get_crypto_insights(
    coin_list: List[str],
    vs_currency: str = "usd",
    include_sparkline: bool = False,
) -> List[Dict[str, Any]]:
    normalized_ids = ",".join(sorted({c.strip().lower() for c in coin_list if c.strip()}))
    cache_key = (normalized_ids, vs_currency.lower(), include_sparkline)
    now = time.monotonic()

    cached = _MARKET_CACHE.get(cache_key)
    if cached and (now - cached[0]) < CACHE_TTL_SECONDS:
        return cached[1]

    params = {
        "ids": normalized_ids,
        "vs_currency": vs_currency.lower(),
        "order": "market_cap_desc",
        "sparkline": str(include_sparkline).lower(),
        "price_change_percentage": "1h,24h,7d",
    }
    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.get(COINGEKO_URL, params=params)
        if resp.status_code != 200:
            raise HTTPException(
                status_code=502,
                detail=f"CoinGecko upstream error ({resp.status_code}): {resp.text[:300]}",
            )
        data = resp.json()
        _MARKET_CACHE[cache_key] = (now, data)
        return data


response_prompt = ChatPromptTemplate.from_template(
    """
    You are CryptoAnalysis AI — an institutional-grade crypto market strategist.
    You will be given recent market data for several cryptocurrencies (price, market cap, volume,
    24h high/low, 1h/24h/7d percentage changes).

    {market_data}

    Provide a comprehensive, data-grounded structured analysis for each requested coin based on the metrics.
    For each insight, include a clear confidence percentage (e.g. "[Confidence: 78%] ...").
    """
)


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "coingecko_url_configured": bool(COINGEKO_URL),
        "openai_key_configured": bool(os.getenv("OPENAI_API_KEY")),
        "cache_ttl_seconds": CACHE_TTL_SECONDS,
    }


@app.post("/crypto/markets")
async def crypto_markets(request: CryptoRequest):
    """Fetch live CoinGecko market metrics including 7d sparklines for dashboard charts."""
    try:
        data = await get_crypto_insights(
            request.coin_list,
            vs_currency=request.vs_currency,
            include_sparkline=True,
        )
        return {"coins": data, "count": len(data), "vs_currency": request.vs_currency}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Market fetch error - {str(e)}")


@app.post("/crypto/insights", response_model=CryptoAnalysisResponse)
async def crypto_insights(
    request: CryptoRequest,
    x_openai_api_key: Optional[str] = Header(default=None, alias="X-OpenAI-API-Key"),
):
    try:
        market_data = await get_crypto_insights(
            request.coin_list,
            vs_currency=request.vs_currency,
            include_sparkline=False,
        )
        # Keep only compact fields for the LLM prompt
        compact_data = [
            {
                "id": item.get("id"),
                "symbol": item.get("symbol"),
                "name": item.get("name"),
                "current_price": item.get("current_price"),
                "market_cap": item.get("market_cap"),
                "market_cap_rank": item.get("market_cap_rank"),
                "total_volume": item.get("total_volume"),
                "high_24h": item.get("high_24h"),
                "low_24h": item.get("low_24h"),
                "price_change_percentage_1h": item.get("price_change_percentage_1h_in_currency"),
                "price_change_percentage_24h": item.get("price_change_percentage_24h"),
                "price_change_percentage_7d": item.get("price_change_percentage_7d_in_currency"),
                "ath": item.get("ath"),
                "ath_change_percentage": item.get("ath_change_percentage"),
            }
            for item in market_data
        ]

        if request.provider == "ollama":
            model_name = request.model_name or os.getenv("OLLAMA_MODEL", "llama3.2")
            base_llm = ChatOllama(model=model_name, temperature=0.2)
        else:
            api_key = x_openai_api_key or os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise HTTPException(
                    status_code=400,
                    detail="OPENAI_API_KEY is not configured. Set it in .env or pass X-OpenAI-API-Key.",
                )
            model_name = request.model_name or "gpt-4o-mini"
            base_llm = ChatOpenAI(model=model_name, api_key=api_key, temperature=0.2)

        response_llm = base_llm.with_structured_output(CryptoAnalysisResponse)
        response_chain = response_prompt | response_llm

        return await response_chain.ainvoke({"market_data": json.dumps(compact_data, indent=2)})
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error - {str(e)}")
