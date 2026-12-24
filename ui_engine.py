"""Backend client, quantitative fallback engine, formatting helpers, and Plotly charts."""

from __future__ import annotations

import re
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import httpx
import plotly.graph_objects as go

COINGECKO_DIRECT_URL = "https://api.coingecko.com/api/v3/coins/markets"

COIN_CATALOG: Dict[str, Dict[str, str]] = {
    "bitcoin": {"symbol": "BTC", "name": "Bitcoin", "category": "Layer 1"},
    "ethereum": {"symbol": "ETH", "name": "Ethereum", "category": "Layer 1"},
    "solana": {"symbol": "SOL", "name": "Solana", "category": "Layer 1"},
    "binancecoin": {"symbol": "BNB", "name": "BNB", "category": "Exchange / L1"},
    "ripple": {"symbol": "XRP", "name": "XRP", "category": "Payments"},
    "cardano": {"symbol": "ADA", "name": "Cardano", "category": "Layer 1"},
    "avalanche-2": {"symbol": "AVAX", "name": "Avalanche", "category": "Layer 1"},
    "dogecoin": {"symbol": "DOGE", "name": "Dogecoin", "category": "Meme"},
    "chainlink": {"symbol": "LINK", "name": "Chainlink", "category": "Oracle / DeFi"},
    "polkadot": {"symbol": "DOT", "name": "Polkadot", "category": "Interoperability"},
    "the-open-network": {"symbol": "TON", "name": "Toncoin", "category": "Layer 1"},
    "sui": {"symbol": "SUI", "name": "Sui", "category": "Layer 1"},
    "near": {"symbol": "NEAR", "name": "NEAR Protocol", "category": "AI / L1"},
    "arbitrum": {"symbol": "ARB", "name": "Arbitrum", "category": "Layer 2"},
    "uniswap": {"symbol": "UNI", "name": "Uniswap", "category": "DeFi"},
    "pepe": {"symbol": "PEPE", "name": "Pepe", "category": "Meme"},
}

PORTFOLIO_PRESETS: Dict[str, List[str]] = {
    "Blue-Chip Core": ["bitcoin", "ethereum", "solana"],
    "Layer-1 Battle": ["bitcoin", "ethereum", "solana", "sui", "avalanche-2"],
    "DeFi & AI Infra": ["ethereum", "chainlink", "uniswap", "near", "arbitrum"],
    "High-Beta Movers": ["solana", "dogecoin", "sui", "pepe"],
}

CURRENCY_SYMBOLS: Dict[str, str] = {
    "usd": "$",
    "eur": "€",
    "gbp": "£",
    "jpy": "¥",
}

SENTIMENT_COLORS: Dict[str, str] = {
    "bullish": "#10B981",
    "neutral": "#F59E0B",
    "bearish": "#EF4444",
}

CHART_PALETTE = [
    "#00F0FF",
    "#6366F1",
    "#10B981",
    "#F59E0B",
    "#EC4899",
    "#A855F7",
    "#38BDF8",
    "#FB7185",
]


def format_currency(value: Optional[float], vs_currency: str = "usd") -> str:
    """Format prices dynamically based on magnitude."""
    if value is None:
        return "N/A"
    sym = CURRENCY_SYMBOLS.get(vs_currency.lower(), "$")
    abs_val = abs(value)
    if abs_val >= 1000:
        return f"{sym}{value:,.2f}"
    if abs_val >= 1:
        return f"{sym}{value:,.3f}"
    if abs_val >= 0.01:
        return f"{sym}{value:,.4f}"
    return f"{sym}{value:,.6f}"


def format_compact_number(value: Optional[float], prefix: str = "$") -> str:
    """Format large numbers as compact K/M/B/T strings."""
    if value is None:
        return "N/A"
    abs_v = abs(value)
    if abs_v >= 1e12:
        return f"{prefix}{value / 1e12:.2f}T"
    if abs_v >= 1e9:
        return f"{prefix}{value / 1e9:.2f}B"
    if abs_v >= 1e6:
        return f"{prefix}{value / 1e6:.2f}M"
    if abs_v >= 1e3:
        return f"{prefix}{value / 1e3:.2f}K"
    return f"{prefix}{value:,.2f}"


def extract_confidence(insight_text: str, default: int = 72) -> int:
    """Extract numeric confidence score (0-100) from an LLM insight string."""
    patterns = [
        r"confidence[:\s]*(\d{1,3})\s*%?",
        r"(\d{1,3})\s*%\s*confidence",
        r"\((\d{1,3})%\)",
        r"(\d{1,3})%",
    ]
    for pattern in patterns:
        match = re.search(pattern, insight_text, flags=re.IGNORECASE)
        if match:
            score = int(match.group(1))
            if 0 <= score <= 100:
                return score
    return default


def check_backend_health(backend_url: str, timeout: float = 3.0) -> Dict[str, Any]:
    """Ping FastAPI /health endpoint and verify it is the Crypto Analysis API."""
    base = backend_url.rstrip("/")
    start = time.perf_counter()
    try:
        with httpx.Client(timeout=timeout) as client:
            resp = client.get(f"{base}/health")
        latency_ms = round((time.perf_counter() - start) * 1000, 1)
        if resp.status_code == 200:
            payload = resp.json()
            if "coingecko_url_configured" in payload:
                return {"online": True, "latency_ms": latency_ms, "details": payload}
            return {
                "online": False,
                "latency_ms": latency_ms,
                "error": f"Different service running on {base} ({payload.get('service', 'unknown')})",
            }
        return {"online": False, "latency_ms": latency_ms, "error": f"HTTP {resp.status_code}"}
    except Exception as exc:
        return {"online": False, "latency_ms": None, "error": str(exc)}


def fetch_market_data(
    backend_url: str,
    coin_ids: List[str],
    vs_currency: str = "usd",
) -> Tuple[List[Dict[str, Any]], str, float]:
    """
    Fetch live CoinGecko market metrics via FastAPI /crypto/markets,
    falling back directly to CoinGecko public API if FastAPI is offline.
    """
    base = backend_url.rstrip("/")
    start = time.perf_counter()
    payload = {"coin_list": coin_ids, "vs_currency": vs_currency}
    try:
        with httpx.Client(timeout=15.0) as client:
            resp = client.post(f"{base}/crypto/markets", json=payload)
            if resp.status_code == 200:
                latency_ms = round((time.perf_counter() - start) * 1000, 1)
                return resp.json().get("coins", []), "FastAPI (/crypto/markets)", latency_ms
    except Exception:
        pass

    # Direct CoinGecko fallback if FastAPI is offline or unreachable
    params = {
        "ids": ",".join(coin_ids),
        "vs_currency": vs_currency.lower(),
        "order": "market_cap_desc",
        "sparkline": "true",
        "price_change_percentage": "1h,24h,7d",
    }
    try:
        with httpx.Client(timeout=15.0) as client:
            resp = client.get(COINGEKO_DIRECT_URL, params=params)
            resp.raise_for_status()
            latency_ms = round((time.perf_counter() - start) * 1000, 1)
            return resp.json(), "CoinGecko Direct Feed", latency_ms
    except Exception as exc:
        latency_ms = round((time.perf_counter() - start) * 1000, 1)
        return _build_offline_market_snapshot(coin_ids), f"Offline Snapshot ({exc.__class__.__name__})", latency_ms


def _build_offline_market_snapshot(coin_ids: List[str]) -> List[Dict[str, Any]]:
    """Deterministic fallback market data if network is completely disconnected."""
    import math

    reference = {
        "bitcoin": (96420.0, 1.91e12, 4.82e10, 2.45, 5.8, 0.42, 1),
        "ethereum": (3685.0, 4.44e11, 2.15e10, 3.12, 7.4, 0.61, 2),
        "solana": (238.4, 1.13e11, 6.45e9, 4.85, 11.2, 0.94, 4),
        "binancecoin": (654.2, 9.52e10, 1.84e9, 1.15, 3.1, 0.18, 5),
        "ripple": (2.41, 1.38e11, 8.91e9, -1.35, 14.8, -0.44, 3),
        "cardano": (1.08, 3.81e10, 1.42e9, 2.05, 6.9, 0.31, 8),
        "chainlink": (24.6, 1.54e10, 9.80e8, 5.42, 12.6, 1.15, 12),
        "dogecoin": (0.412, 6.05e10, 4.10e9, -2.18, -3.4, -0.75, 7),
    }
    rows: List[Dict[str, Any]] = []
    for idx, cid in enumerate(coin_ids):
        price, mcap, vol, chg24, chg7d, chg1h, rank = reference.get(
            cid, (18.5 + idx * 4.2, 4.2e9, 3.1e8, 1.4 - idx * 0.8, 3.2, 0.25, 25 + idx)
        )
        start_price = price / max(0.25, 1.0 + chg7d / 100.0)
        spark: List[float] = []
        steps = 48
        for i in range(steps):
            t = i / (steps - 1)
            trend = start_price + (price - start_price) * t
            # Realistic intraday swing envelope that tapers cleanly to exact start/end prices
            envelope = math.sin(math.pi * t)
            wave = (
                0.018 * math.sin(2.4 * math.pi * t + idx * 1.1)
                + 0.009 * math.cos(5.7 * math.pi * t + idx * 0.7)
            ) * envelope
            spark.append(round(trend * (1.0 + wave), 6))

        high_24 = round(price * (1.012 if chg24 >= 0 else 1.038), 6)
        low_24 = round(price * (0.962 if chg24 >= 0 else 0.988), 6)
        rows.append(
            {
                "id": cid,
                "symbol": COIN_CATALOG.get(cid, {}).get("symbol", cid[:4]).lower(),
                "name": COIN_CATALOG.get(cid, {}).get("name", cid.title()),
                "image": "",
                "current_price": price,
                "market_cap": mcap,
                "market_cap_rank": rank,
                "total_volume": vol,
                "high_24h": high_24,
                "low_24h": low_24,
                "price_change_percentage_1h_in_currency": chg1h,
                "price_change_percentage_24h": chg24,
                "price_change_percentage_7d_in_currency": chg7d,
                "ath": round(price * 1.18, 4),
                "ath_change_percentage": -15.2,
                "sparkline_in_7d": {"price": spark},
            }
        )
    return rows


def fetch_ai_insights(
    backend_url: str,
    coin_ids: List[str],
    vs_currency: str = "usd",
    provider: str = "openai",
    model_name: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Tuple[Optional[Dict[str, Any]], float, Optional[str]]:
    """Call FastAPI POST /crypto/insights and return (json_data, latency_ms, error_msg)."""
    base = backend_url.rstrip("/")
    payload: Dict[str, Any] = {
        "coin_list": coin_ids,
        "vs_currency": vs_currency,
        "provider": provider,
    }
    if model_name:
        payload["model_name"] = model_name

    headers: Dict[str, str] = {}
    if api_key and api_key.strip():
        headers["X-OpenAI-API-Key"] = api_key.strip()

    start = time.perf_counter()
    try:
        with httpx.Client(timeout=45.0) as client:
            resp = client.post(f"{base}/crypto/insights", json=payload, headers=headers)
        latency_ms = round((time.perf_counter() - start) * 1000, 1)
        if resp.status_code == 200:
            return resp.json(), latency_ms, None
        detail = resp.text
        try:
            detail = resp.json().get("detail", resp.text)
        except Exception:
            pass
        return None, latency_ms, f"HTTP {resp.status_code}: {detail}"
    except Exception as exc:
        latency_ms = round((time.perf_counter() - start) * 1000, 1)
        return None, latency_ms, str(exc)


def generate_quantitative_analysis(
    market_data: List[Dict[str, Any]],
    vs_currency: str = "usd",
) -> Dict[str, Any]:
    """
    Generate a data-grounded CryptoAnalysisResponse-compatible payload from live
    market metrics when an LLM API key is unavailable or Sandbox mode is chosen.
    """
    analysis_items: List[Dict[str, Any]] = []
    for coin in market_data:
        name = coin.get("name") or coin.get("id", "Asset").title()
        symbol = (coin.get("symbol") or "").upper()
        price = coin.get("current_price") or 0.0
        chg_1h = coin.get("price_change_percentage_1h_in_currency") or 0.0
        chg_24h = coin.get("price_change_percentage_24h") or 0.0
        chg_7d = coin.get("price_change_percentage_7d_in_currency") or 0.0
        mcap = coin.get("market_cap") or 0.0
        vol = coin.get("total_volume") or 0.0
        high_24 = coin.get("high_24h") or price
        low_24 = coin.get("low_24h") or price
        ath_chg = coin.get("ath_change_percentage") or 0.0

        turnover = (vol / mcap * 100) if mcap > 0 else 0.0
        range_pct = ((high_24 - low_24) / price * 100) if price > 0 else 0.0
        composite_score = 0.45 * chg_24h + 0.35 * chg_7d + 0.20 * chg_1h

        if composite_score >= 1.5:
            sentiment = "bullish"
        elif composite_score <= -1.5:
            sentiment = "bearish"
        else:
            sentiment = "neutral"

        range_pos = (
            ((price - low_24) / (high_24 - low_24) * 100)
            if (high_24 - low_24) > 0
            else 50.0
        )

        conf_1 = max(55, min(92, int(68 + abs(chg_24h) * 2.1)))
        conf_2 = max(52, min(89, int(64 + min(turnover, 18) * 1.4)))
        conf_3 = max(50, min(86, int(60 + abs(chg_7d) * 1.3)))

        summary = (
            f"{name} ({symbol}) trades at {format_currency(price, vs_currency)} with a 24h move of "
            f"{chg_24h:+.2f}% and 7d trend of {chg_7d:+.2f}%. Intraday liquidity turnover stands at "
            f"{turnover:.2f}% of market cap ({format_compact_number(vol)} volume), positioning price at "
            f"{range_pos:.0f}% of its 24h range."
        )

        key_factors = [
            {
                "factor": "Multi-Timeframe Momentum",
                "impact": (
                    f"1h ({chg_1h:+.2f}%), 24h ({chg_24h:+.2f}%), and 7d ({chg_7d:+.2f}%) return "
                    f"alignment signals {sentiment} order-flow pressure."
                ),
            },
            {
                "factor": "Liquidity & Volume Turnover",
                "impact": (
                    f"24h volume/market-cap ratio of {turnover:.2f}% indicates "
                    f"{'elevated institutional/speculative participation' if turnover > 5 else 'steady organic spot depth'}."
                ),
            },
            {
                "factor": "Intraday Range & ATH Distance",
                "impact": (
                    f"Trading {range_pct:.2f}% intraday spread ({format_currency(low_24, vs_currency)}–"
                    f"{format_currency(high_24, vs_currency)}) while sitting {ath_chg:.1f}% from ATH."
                ),
            },
        ]

        if sentiment == "bullish":
            insights = [
                f"[Confidence: {conf_1}%] Sustained bids above {format_currency(low_24, vs_currency)} support continuation toward {format_currency(high_24 * 1.03, vs_currency)} if volume holds.",
                f"[Confidence: {conf_2}%] Positive 7d slope ({chg_7d:+.2f}%) combined with {turnover:.1f}% turnover favors dip-accumulation over mean-reversion.",
                f"[Confidence: {conf_3}%] Watch {format_currency(high_24, vs_currency)} breakout confirmation; failure to hold 24h midpoint risks short-term consolidation.",
            ]
        elif sentiment == "bearish":
            insights = [
                f"[Confidence: {conf_1}%] Downward pressure ({chg_24h:+.2f}% 24h) keeps near-term focus on defensive support near {format_currency(low_24 * 0.97, vs_currency)}.",
                f"[Confidence: {conf_2}%] Reclaiming the 24h midpoint ({format_currency((high_24 + low_24) / 2, vs_currency)}) is required to neutralize selling momentum.",
                f"[Confidence: {conf_3}%] Elevated {range_pct:.1f}% intraday volatility warrants staggered sizing until 1h momentum stabilizes.",
            ]
        else:
            insights = [
                f"[Confidence: {conf_1}%] Range-bound structure between {format_currency(low_24, vs_currency)} and {format_currency(high_24, vs_currency)} suggests equilibrium ahead of a catalyst.",
                f"[Confidence: {conf_2}%] Moderate {turnover:.1f}% liquidity turnover points to balanced buyer/seller absorption.",
                f"[Confidence: {conf_3}%] Breakout above {format_currency(high_24, vs_currency)} or breakdown below {format_currency(low_24, vs_currency)} will set the next directional leg.",
            ]

        analysis_items.append(
            {
                "coin": coin.get("id", name.lower()),
                "summary": summary,
                "sentiment": sentiment,
                "key_factors": key_factors,
                "insights": insights,
            }
        )

    return {"analysis": analysis_items}


def match_analysis_to_coin(
    analysis_list: List[Dict[str, Any]],
    coin_data: Dict[str, Any],
) -> Optional[Dict[str, Any]]:
    """Match an LLM CoinMarketAnalysis entry to a CoinGecko coin dict robustly."""
    cid = (coin_data.get("id") or "").lower()
    sym = (coin_data.get("symbol") or "").lower()
    name = (coin_data.get("name") or "").lower()
    for item in analysis_list:
        label = (item.get("coin") or "").strip().lower()
        if label in {cid, sym, name} or cid in label or name in label or sym == label:
            return item
    return None


# ---------------------------------------------------------------------------
# Interactive Plotly Visuals (Zero pandas dependency)
# ---------------------------------------------------------------------------

def build_sparkline_figure(
    prices: List[float],
    is_positive: bool = True,
    vs_currency: str = "usd",
) -> go.Figure:
    """Create a tight-scaled, clear interactive 7d sparkline chart."""
    line_color = "#10B981" if is_positive else "#EF4444"
    fill_color = "rgba(16, 185, 129, 0.18)" if is_positive else "rgba(239, 68, 68, 0.18)"
    sym = CURRENCY_SYMBOLS.get(vs_currency.lower(), "$")
    if not prices or len(prices) < 2:
        prices = [1.0, 1.0]

    y_min = min(prices)
    y_max = max(prices)
    span = max(y_max - y_min, abs(y_max) * 0.005, 1e-6)
    y_floor = y_min - span * 0.14
    y_ceil = y_max + span * 0.14

    x_vals = list(range(len(prices)))
    fig = go.Figure()
    # Invisible baseline trace so fill='tonexty' hugs the price range instead of dragging Y-axis to 0
    fig.add_trace(
        go.Scatter(
            x=x_vals,
            y=[y_floor] * len(prices),
            mode="lines",
            line=dict(width=0, color="rgba(0,0,0,0)"),
            hoverinfo="skip",
            showlegend=False,
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x_vals,
            y=prices,
            mode="lines",
            line=dict(color=line_color, width=2.4, shape="spline"),
            fill="tonexty",
            fillcolor=fill_color,
            hovertemplate=f"Step %{{x}}<br>Price: {sym}%{{y:,.4f}}<extra></extra>",
            showlegend=False,
        )
    )
    # Highlight latest point with a crisp glowing dot
    fig.add_trace(
        go.Scatter(
            x=[x_vals[-1]],
            y=[prices[-1]],
            mode="markers",
            marker=dict(color=line_color, size=7, line=dict(color="#FFFFFF", width=1.5)),
            hoverinfo="skip",
            showlegend=False,
        )
    )
    fig.add_hline(
        y=prices[0],
        line_dash="dot",
        line_color="rgba(148, 163, 184, 0.35)",
        line_width=1,
    )
    fig.update_layout(
        height=145,
        margin=dict(l=4, r=6, t=6, b=4),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15, 23, 42, 0.35)",
        xaxis=dict(visible=False, showgrid=False),
        yaxis=dict(
            range=[y_floor, y_ceil],
            showgrid=True,
            gridcolor="rgba(148, 163, 184, 0.08)",
            tickfont=dict(color="#64748B", size=9),
            tickprefix=sym,
            nticks=3,
            side="right",
        ),
        showlegend=False,
    )
    return fig


def build_sentiment_donut(sentiment_counts: Dict[str, int]) -> go.Figure:
    """Build an interactive Sentiment Distribution donut chart without label/legend overlap."""
    raw_labels = ["Bullish", "Neutral", "Bearish"]
    values = [
        sentiment_counts.get("bullish", 0),
        sentiment_counts.get("neutral", 0),
        sentiment_counts.get("bearish", 0),
    ]
    total = sum(values)
    legend_labels = [f"{lbl} ({val})" for lbl, val in zip(raw_labels, values)]
    inside_text = [
        f"{round(val / total * 100)}%" if (total > 0 and val > 0) else ""
        for val in values
    ]
    colors = ["#10B981", "#F59E0B", "#EF4444"]

    fig = go.Figure(
        go.Pie(
            labels=legend_labels,
            values=values,
            hole=0.66,
            sort=False,
            direction="clockwise",
            marker=dict(colors=colors, line=dict(color="#060913", width=3)),
            text=inside_text,
            textinfo="text",
            textposition="inside",
            insidetextorientation="horizontal",
            textfont=dict(color="#060913", size=13, family="Inter"),
            hovertemplate="%{label} (%{percent})<extra></extra>",
        )
    )
    fig.add_annotation(
        text=f"<b>{total}</b><br><span style='font-size:11px;color:#94A3B8'>Assets</span>",
        x=0.5,
        y=0.5,
        font=dict(size=22, color="#F8FAFC", family="JetBrains Mono"),
        showarrow=False,
    )
    fig.update_layout(
        height=260,
        margin=dict(l=16, r=16, t=16, b=46),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.06,
            xanchor="center",
            x=0.5,
            font=dict(color="#E2E8F0", size=12),
            itemwidth=30,
        ),
    )
    return fig


def build_sentiment_gauge(score: float) -> go.Figure:
    """Build an interactive radial Sentiment Index gauge (0-100)."""
    bar_color = "#10B981" if score >= 60 else ("#F59E0B" if score >= 40 else "#EF4444")
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number=dict(font=dict(size=34, color="#F8FAFC", family="JetBrains Mono")),
            gauge=dict(
                axis=dict(range=[0, 100], tickcolor="#64748B", tickfont=dict(color="#94A3B8", size=10)),
                bar=dict(color=bar_color, thickness=0.35),
                bgcolor="rgba(30, 41, 59, 0.55)",
                borderwidth=0,
                steps=[
                    dict(range=[0, 35], color="rgba(239, 68, 68, 0.18)"),
                    dict(range=[35, 65], color="rgba(245, 158, 11, 0.18)"),
                    dict(range=[65, 100], color="rgba(16, 185, 129, 0.18)"),
                ],
            ),
        )
    )
    fig.update_layout(
        height=220,
        margin=dict(l=20, r=20, t=25, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#E2E8F0"),
    )
    return fig


def build_normalized_performance_chart(coins_data: List[Dict[str, Any]]) -> go.Figure:
    """Compare 7-day price trajectories normalized to 100 at T-7d."""
    fig = go.Figure()
    for idx, coin in enumerate(coins_data):
        prices = (coin.get("sparkline_in_7d") or {}).get("price") or []
        if len(prices) < 2 or prices[0] == 0:
            continue
        base = prices[0]
        indexed = [round((p / base) * 100, 2) for p in prices]
        sym = (coin.get("symbol") or coin.get("id", "")).upper()
        color = CHART_PALETTE[idx % len(CHART_PALETTE)]
        fig.add_trace(
            go.Scatter(
                x=list(range(len(indexed))),
                y=indexed,
                mode="lines",
                name=f"{sym} ({indexed[-1] - 100:+.1f}%)",
                line=dict(color=color, width=2.5),
                hovertemplate=f"<b>{sym}</b><br>Step %{{x}}<br>Index: %{{y:.2f}}<extra></extra>",
            )
        )

    fig.add_hline(y=100, line_dash="dot", line_color="rgba(148, 163, 184, 0.45)")
    fig.update_layout(
        title=dict(text="7-Day Relative Performance Race (Base = 100)", font=dict(color="#F1F5F9", size=15)),
        height=370,
        margin=dict(l=16, r=16, t=48, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15, 23, 42, 0.45)",
        xaxis=dict(title="7-Day Hourly Steps", gridcolor="rgba(148,163,184,0.1)", color="#94A3B8"),
        yaxis=dict(title="Indexed Value (Start = 100)", gridcolor="rgba(148,163,184,0.1)", color="#94A3B8"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color="#E2E8F0")),
        hovermode="x unified",
    )
    return fig


def build_momentum_comparison_chart(coins_data: List[Dict[str, Any]]) -> go.Figure:
    """Grouped bar chart comparing 1h, 24h, and 7d % price changes."""
    symbols = [(c.get("symbol") or c.get("id", "")).upper() for c in coins_data]
    chg_1h = [round(c.get("price_change_percentage_1h_in_currency") or 0.0, 2) for c in coins_data]
    chg_24h = [round(c.get("price_change_percentage_24h") or 0.0, 2) for c in coins_data]
    chg_7d = [round(c.get("price_change_percentage_7d_in_currency") or 0.0, 2) for c in coins_data]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="1h %", x=symbols, y=chg_1h, marker_color="#38BDF8"))
    fig.add_trace(go.Bar(name="24h %", x=symbols, y=chg_24h, marker_color="#6366F1"))
    fig.add_trace(go.Bar(name="7d %", x=symbols, y=chg_7d, marker_color="#10B981"))

    fig.add_hline(y=0, line_color="rgba(148,163,184,0.45)", line_width=1)
    fig.update_layout(
        title=dict(text="Multi-Timeframe Momentum Matrix (1h / 24h / 7d)", font=dict(color="#F1F5F9", size=15)),
        barmode="group",
        height=370,
        margin=dict(l=16, r=16, t=48, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15, 23, 42, 0.45)",
        xaxis=dict(gridcolor="rgba(148,163,184,0.08)", color="#CBD5E1"),
        yaxis=dict(title="Return (%)", gridcolor="rgba(148,163,184,0.1)", color="#94A3B8"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color="#E2E8F0")),
    )
    return fig


def build_liquidity_bubble_chart(
    coins_data: List[Dict[str, Any]],
    analysis_list: List[Dict[str, Any]],
) -> go.Figure:
    """Bubble scatter: 24h Change % vs Liquidity Turnover %, sized by Market Cap & colored by AI Sentiment."""
    fig = go.Figure()
    max_mcap = max([(c.get("market_cap") or 1) for c in coins_data] or [1])

    for sentiment_key in ["bullish", "neutral", "bearish"]:
        xs, ys, sizes, texts, hovers = [], [], [], [], []
        for coin in coins_data:
            matched = match_analysis_to_coin(analysis_list, coin)
            sent = (matched.get("sentiment") if matched else "neutral").lower()
            if sent != sentiment_key:
                continue
            mcap = coin.get("market_cap") or 1
            vol = coin.get("total_volume") or 0
            turnover = round((vol / mcap) * 100, 2) if mcap > 0 else 0.0
            chg24 = round(coin.get("price_change_percentage_24h") or 0.0, 2)
            sym = (coin.get("symbol") or coin.get("id", "")).upper()

            xs.append(chg24)
            ys.append(turnover)
            sizes.append(max(18, (mcap / max_mcap) ** 0.45 * 58))
            texts.append(sym)
            hovers.append(
                f"<b>{coin.get('name', sym)} ({sym})</b><br>"
                f"24h Return: {chg24:+.2f}%<br>"
                f"Vol/MCap Turnover: {turnover:.2f}%<br>"
                f"Market Cap: {format_compact_number(mcap)}<br>"
                f"AI Sentiment: {sent.upper()}"
            )

        if xs:
            fig.add_trace(
                go.Scatter(
                    x=xs,
                    y=ys,
                    mode="markers+text",
                    name=sentiment_key.title(),
                    text=texts,
                    textposition="top center",
                    textfont=dict(color="#F8FAFC", size=11),
                    hovertext=hovers,
                    hoverinfo="text",
                    marker=dict(
                        size=sizes,
                        color=SENTIMENT_COLORS[sentiment_key],
                        opacity=0.82,
                        line=dict(color="#0F172A", width=2),
                    ),
                )
            )

    fig.add_vline(x=0, line_dash="dot", line_color="rgba(148,163,184,0.4)")
    fig.update_layout(
        title=dict(text="Liquidity Turnover vs. 24h Return (Bubble = Market Cap)", font=dict(color="#F1F5F9", size=15)),
        height=370,
        margin=dict(l=16, r=16, t=48, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15, 23, 42, 0.45)",
        xaxis=dict(title="24h Price Change (%)", gridcolor="rgba(148,163,184,0.1)", color="#94A3B8"),
        yaxis=dict(title="24h Volume / Market Cap (%)", gridcolor="rgba(148,163,184,0.1)", color="#94A3B8"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color="#E2E8F0")),
    )
    return fig


def build_portfolio_allocation_chart(
    allocations: Dict[str, float],
    coins_data: List[Dict[str, Any]],
) -> go.Figure:
    """Donut chart showing hypothetical portfolio allocation by USD weight."""
    labels, values = [], []
    for coin in coins_data:
        cid = coin.get("id", "")
        amt = allocations.get(cid, 0.0)
        if amt > 0:
            sym = (coin.get("symbol") or cid).upper()
            labels.append(f"{sym}")
            values.append(round(amt, 2))

    fig = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.62,
            marker=dict(colors=CHART_PALETTE[: len(labels)], line=dict(color="#060913", width=2)),
            textinfo="percent",
            textposition="inside",
            insidetextorientation="horizontal",
            textfont=dict(color="#060913", size=12),
            hovertemplate="<b>%{label}</b><br>Allocation: $%{value:,.2f} (%{percent})<extra></extra>",
        )
    )
    fig.update_layout(
        title=dict(text="Capital Allocation Breakdown", font=dict(color="#F1F5F9", size=15)),
        height=330,
        margin=dict(l=16, r=16, t=48, b=46),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.06,
            xanchor="center",
            x=0.5,
            font=dict(color="#CBD5E1", size=11),
        ),
    )
    return fig


def build_markdown_report(
    coins_data: List[Dict[str, Any]],
    analysis_payload: Dict[str, Any],
    source_mode: str,
    vs_currency: str = "usd",
) -> str:
    """Export a clean executive Markdown brief from the current analysis session."""
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# CryptoPulse AI — Executive Market Intelligence Report",
        f"- **Generated:** {timestamp}",
        f"- **Intelligence Engine:** {source_mode}",
        f"- **Quote Currency:** {vs_currency.upper()}",
        "",
        "---",
        "",
    ]
    analysis_list = analysis_payload.get("analysis", [])
    for coin in coins_data:
        name = coin.get("name", coin.get("id", ""))
        symbol = (coin.get("symbol") or "").upper()
        price = format_currency(coin.get("current_price"), vs_currency)
        chg24 = coin.get("price_change_percentage_24h") or 0.0
        chg7d = coin.get("price_change_percentage_7d_in_currency") or 0.0
        matched = match_analysis_to_coin(analysis_list, coin) or {}
        sentiment = (matched.get("sentiment") or "neutral").upper()

        lines.append(f"## {name} ({symbol}) — `{sentiment}`")
        lines.append(
            f"**Live Price:** {price} | **24h:** {chg24:+.2f}% | **7d:** {chg7d:+.2f}% | "
            f"**Market Cap:** {format_compact_number(coin.get('market_cap'))}"
        )
        lines.append("")
        lines.append(f"### Summary\n{matched.get('summary', 'N/A')}")
        lines.append("")
        lines.append("### Key Market Factors")
        for factor in matched.get("key_factors", []):
            lines.append(f"- **{factor.get('factor', '')}:** {factor.get('impact', '')}")
        lines.append("")
        lines.append("### AI Predictions & Insights")
        for insight in matched.get("insights", []):
            lines.append(f"- {insight}")
        lines.append("")
        lines.append("---")
        lines.append("")
    return "\n".join(lines)
