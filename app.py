# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""CryptoPulse AI — Interactive Crypto Market & LLM Intelligence Terminal."""

from __future__ import annotations

import html
import json
from datetime import datetime
from typing import Any, Dict, List

import streamlit as st

from ui_engine import (
    COIN_CATALOG,
    PORTFOLIO_PRESETS,
    SENTIMENT_COLORS,
    build_liquidity_bubble_chart,
    build_markdown_report,
    build_momentum_comparison_chart,
    build_normalized_performance_chart,
    build_portfolio_allocation_chart,
    build_sentiment_donut,
    build_sentiment_gauge,
    build_sparkline_figure,
    check_backend_health,
    extract_confidence,
    fetch_ai_insights,
    fetch_market_data,
    format_compact_number,
    format_currency,
    generate_quantitative_analysis,
    match_analysis_to_coin,
)

st.set_page_config(
    page_title="CryptoPulse AI | Market Intelligence Terminal",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Global Glassmorphic Dark Terminal Styling
# ---------------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&family=Space+Grotesk:wght@600;700&display=swap');

:root {
    --bg-primary: #060913;
    --bg-card: rgba(13, 20, 36, 0.78);
    --border-subtle: rgba(99, 102, 241, 0.22);
    --border-glow: rgba(0, 240, 255, 0.42);
    --cyan: #00F0FF;
    --indigo: #6366F1;
    --emerald: #10B981;
    --amber: #F59E0B;
    --crimson: #EF4444;
    --text-main: #F1F5F9;
    --text-muted: #94A3B8;
}

.stApp {
    background:
        radial-gradient(circle at 12% 8%, rgba(0, 240, 255, 0.08), transparent 34%),
        radial-gradient(circle at 88% 12%, rgba(99, 102, 241, 0.11), transparent 36%),
        radial-gradient(circle at 50% 95%, rgba(16, 185, 129, 0.06), transparent 40%),
        #060913;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--text-main);
}

/* Hide default streamlit chrome clutter while keeping sidebar toggle */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] {
    background: rgba(6, 9, 19, 0.55);
    backdrop-filter: blur(10px);
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #090E1C 0%, #060913 100%);
    border-right: 1px solid rgba(99, 102, 241, 0.18);
}

/* Typography helpers */
.mono {
    font-family: 'JetBrains Mono', monospace;
    font-variant-numeric: tabular-nums;
}

/* Hero Command Banner */
.hero-banner {
    background: linear-gradient(135deg, rgba(15, 23, 42, 0.92) 0%, rgba(17, 24, 52, 0.84) 55%, rgba(6, 78, 99, 0.35) 100%);
    border: 1px solid rgba(0, 240, 255, 0.28);
    border-radius: 18px;
    padding: 22px 26px;
    margin-bottom: 18px;
    box-shadow: 0 12px 40px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.06);
    position: relative;
    overflow: hidden;
}

.hero-top {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 14px;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.85rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    background: linear-gradient(90deg, #FFFFFF 0%, #00F0FF 55%, #818CF8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
}

.hero-sub {
    color: #94A3B8;
    font-size: 0.92rem;
    margin-top: 4px;
}

.pill-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
}

.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 12px;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    border: 1px solid rgba(148, 163, 184, 0.25);
    background: rgba(15, 23, 42, 0.75);
    color: #E2E8F0;
}

.pill-online {
    border-color: rgba(16, 185, 129, 0.45);
    background: rgba(16, 185, 129, 0.12);
    color: #34D399;
}

.pill-warn {
    border-color: rgba(245, 158, 11, 0.45);
    background: rgba(245, 158, 11, 0.12);
    color: #FBBF24;
}

.pill-cyan {
    border-color: rgba(0, 240, 255, 0.42);
    background: rgba(0, 240, 255, 0.1);
    color: #22D3EE;
}

.pulse-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #10B981;
    box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7);
    animation: pulse-ring 1.8s infinite;
}

@keyframes pulse-ring {
    0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.65); }
    70% { box-shadow: 0 0 0 7px rgba(16, 185, 129, 0); }
    100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
}

/* KPI Glass Cards */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 18px;
}

@media (max-width: 960px) {
    .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

.kpi-card {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 15px 18px;
    backdrop-filter: blur(12px);
    transition: transform 0.18s ease, border-color 0.18s ease;
}

.kpi-card:hover {
    transform: translateY(-2px);
    border-color: var(--border-glow);
}

.kpi-label {
    font-size: 0.74rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #94A3B8;
    font-weight: 600;
}

.kpi-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.48rem;
    font-weight: 700;
    color: #F8FAFC;
    margin-top: 6px;
}

.kpi-sub {
    font-size: 0.78rem;
    color: #94A3B8;
    margin-top: 4px;
}

/* Live Ticker Strip */
.ticker-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 12px;
    margin-bottom: 18px;
}

.ticker-card {
    background: rgba(13, 20, 36, 0.85);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 14px;
    padding: 13px 15px;
    transition: border-color 0.2s ease, transform 0.2s ease;
}

.ticker-card:hover {
    border-color: rgba(0, 240, 255, 0.45);
    transform: translateY(-2px);
}

.ticker-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
}

.coin-id-wrap {
    display: flex;
    align-items: center;
    gap: 8px;
}

.coin-logo {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    object-fit: cover;
}

.coin-sym {
    font-weight: 700;
    font-size: 0.95rem;
    color: #F8FAFC;
}

.coin-rank {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: #94A3B8;
    background: rgba(148, 163, 184, 0.12);
    padding: 2px 7px;
    border-radius: 6px;
}

.ticker-price {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.22rem;
    font-weight: 700;
    color: #FFFFFF;
}

.delta-up { color: #34D399; font-weight: 600; font-family: 'JetBrains Mono', monospace; font-size: 0.82rem; }
.delta-down { color: #F87171; font-weight: 600; font-family: 'JetBrains Mono', monospace; font-size: 0.82rem; }

.range-track {
    height: 5px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.18);
    margin-top: 8px;
    overflow: hidden;
}

.range-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #6366F1, #00F0FF);
}

/* AI Coin Intelligence Cards */
.intel-header-card {
    background: linear-gradient(145deg, rgba(15, 23, 42, 0.92), rgba(13, 20, 36, 0.78));
    border: 1px solid rgba(99, 102, 241, 0.25);
    border-radius: 16px;
    padding: 18px 20px;
    margin-bottom: 10px;
}

.sentiment-badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

.sent-bullish {
    background: rgba(16, 185, 129, 0.16);
    color: #34D399;
    border: 1px solid rgba(16, 185, 129, 0.45);
}

.sent-bearish {
    background: rgba(239, 68, 68, 0.16);
    color: #F87171;
    border: 1px solid rgba(239, 68, 68, 0.45);
}

.sent-neutral {
    background: rgba(245, 158, 11, 0.16);
    color: #FBBF24;
    border: 1px solid rgba(245, 158, 11, 0.45);
}

.factor-card {
    background: rgba(15, 23, 42, 0.65);
    border-left: 3px solid #00F0FF;
    border-radius: 10px;
    padding: 10px 13px;
    margin-bottom: 8px;
}

.factor-title {
    font-weight: 600;
    color: #E2E8F0;
    font-size: 0.88rem;
    margin-bottom: 3px;
}

.factor-impact {
    color: #94A3B8;
    font-size: 0.82rem;
    line-height: 1.45;
}

.insight-row {
    background: rgba(15, 23, 42, 0.55);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 10px;
    padding: 10px 13px;
    margin-bottom: 8px;
}

.conf-bar-bg {
    height: 6px;
    background: rgba(148, 163, 184, 0.16);
    border-radius: 999px;
    margin-top: 6px;
    overflow: hidden;
}

.conf-bar-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #6366F1, #10B981);
}

/* Styled Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: rgba(13, 20, 36, 0.7);
    padding: 6px;
    border-radius: 14px;
    border: 1px solid rgba(99, 102, 241, 0.2);
}

.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    padding: 8px 16px;
    font-weight: 600;
    color: #94A3B8;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(90deg, rgba(0, 240, 255, 0.16), rgba(99, 102, 241, 0.22)) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(0, 240, 255, 0.35) !important;
}

/* Architecture pipeline box */
.arch-flow {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
    margin: 12px 0 18px 0;
}

@media (max-width: 960px) {
    .arch-flow { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

.arch-node {
    background: rgba(15, 23, 42, 0.85);
    border: 1px solid rgba(0, 240, 255, 0.28);
    border-radius: 14px;
    padding: 14px;
    text-align: center;
}

.arch-step {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: #00F0FF;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

.arch-name {
    font-weight: 700;
    color: #F8FAFC;
    margin-top: 4px;
    font-size: 0.96rem;
}

.arch-desc {
    font-size: 0.78rem;
    color: #94A3B8;
    margin-top: 4px;
}

/* Styled custom market data table */
.market-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.86rem;
    background: rgba(13, 20, 36, 0.75);
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(99, 102, 241, 0.22);
}

.market-table th {
    text-align: left;
    padding: 11px 14px;
    background: rgba(15, 23, 42, 0.95);
    color: #94A3B8;
    font-size: 0.74rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    border-bottom: 1px solid rgba(148, 163, 184, 0.18);
}

.market-table td {
    padding: 10px 14px;
    border-bottom: 1px solid rgba(148, 163, 184, 0.1);
    color: #E2E8F0;
}

.market-table tr:hover td {
    background: rgba(0, 240, 255, 0.05);
}
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Session State Initialization
# ---------------------------------------------------------------------------
if "selected_coins" not in st.session_state:
    st.session_state.selected_coins = ["bitcoin", "ethereum", "solana"]
if "history" not in st.session_state:
    st.session_state.history = []
if "active_result" not in st.session_state:
    st.session_state.active_result = None


def execute_analysis_pipeline(
    backend_url: str,
    coin_ids: List[str],
    vs_currency: str,
    exec_mode: str,
    provider: str,
    model_name: str,
    api_key: str,
) -> Dict[str, Any]:
    """Run market data fetch + AI structured analysis (live or hybrid fallback)."""
    market_data, market_source, market_latency = fetch_market_data(
        backend_url=backend_url,
        coin_ids=coin_ids,
        vs_currency=vs_currency,
    )

    ai_payload = None
    ai_latency = 0.0
    ai_error = None
    ai_source = "Quantitative Signal Engine (Demo)"

    if exec_mode in {"Smart Hybrid (FastAPI LLM -> Quant Fallback)", "Live FastAPI + LLM Only"}:
        ai_payload, ai_latency, ai_error = fetch_ai_insights(
            backend_url=backend_url,
            coin_ids=coin_ids,
            vs_currency=vs_currency,
            provider=provider,
            model_name=model_name,
            api_key=api_key,
        )
        if ai_payload is not None:
            ai_source = f"FastAPI + LangChain ({provider}:{model_name})"

    if ai_payload is None:
        if exec_mode == "Live FastAPI + LLM Only":
            ai_source = "Live LLM Failed"
            ai_payload = {"analysis": []}
        else:
            ai_payload = generate_quantitative_analysis(market_data, vs_currency=vs_currency)
            ai_source = (
                "Quantitative Signal Engine (Fallback)"
                if ai_error
                else "Quantitative Signal Engine (Demo)"
            )

    result = {
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "coin_ids": list(coin_ids),
        "vs_currency": vs_currency,
        "market_data": market_data,
        "market_source": market_source,
        "market_latency_ms": market_latency,
        "analysis_payload": ai_payload,
        "ai_source": ai_source,
        "ai_latency_ms": ai_latency,
        "ai_error": ai_error,
        "request_payload": {
            "coin_list": coin_ids,
            "vs_currency": vs_currency,
            "provider": provider,
            "model_name": model_name,
        },
    }
    return result


# ---------------------------------------------------------------------------
# Sidebar: Control Tower
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## ⚡ Control Tower")
    st.caption("Configure asset basket, backend gateway & AI engine")

    st.markdown("#### 🎯 Quick Portfolio Presets")
    preset_cols = st.columns(2)
    for idx, (preset_name, preset_coins) in enumerate(PORTFOLIO_PRESETS.items()):
        col = preset_cols[idx % 2]
        if col.button(preset_name, width="stretch", key=f"preset_{idx}"):
            st.session_state.selected_coins = list(preset_coins)
            st.rerun()

    catalog_ids = list(COIN_CATALOG.keys())
    # Ensure any custom coins remain selectable
    for cid in st.session_state.selected_coins:
        if cid not in catalog_ids:
            catalog_ids.append(cid)

    selected = st.multiselect(
        "Tracked Cryptocurrencies",
        options=catalog_ids,
        default=st.session_state.selected_coins,
        format_func=lambda cid: (
            f"{COIN_CATALOG[cid]['symbol']} — {COIN_CATALOG[cid]['name']}"
            if cid in COIN_CATALOG
            else cid.title()
        ),
    )
    if selected:
        st.session_state.selected_coins = selected

    custom_coin = st.text_input(
        "Add Custom CoinGecko ID",
        placeholder="e.g. litecoin, aptos, render-token",
    )
    if st.button("➕ Add Custom Asset", width="stretch") and custom_coin.strip():
        new_id = custom_coin.strip().lower()
        if new_id not in st.session_state.selected_coins:
            st.session_state.selected_coins.append(new_id)
            st.rerun()

    vs_currency = st.selectbox(
        "Quote Currency",
        options=["usd", "eur", "gbp", "jpy"],
        format_func=lambda c: c.upper(),
        index=0,
    )

    st.divider()
    st.markdown("#### 🔌 FastAPI & LLM Pipeline")
    default_backend = "http://127.0.0.1:8000"
    if not check_backend_health(default_backend)["online"] and check_backend_health("http://127.0.0.1:8001")["online"]:
        default_backend = "http://127.0.0.1:8001"
    backend_url = st.text_input("FastAPI Base URL", value=default_backend)
    health = check_backend_health(backend_url)

    if health["online"]:
        openai_env = health["details"].get("openai_key_configured", False)
        st.success(
            f"Backend Online ({health['latency_ms']} ms) • "
            f".env Key: {'Configured' if openai_env else 'Not Set'}"
        )
    else:
        st.warning("FastAPI Offline — Live Market Direct & Fallback Active")

    exec_mode = st.selectbox(
        "Intelligence Mode",
        options=[
            "Smart Hybrid (FastAPI LLM -> Quant Fallback)",
            "Live FastAPI + LLM Only",
            "Quantitative Demo Sandbox",
        ],
        index=0,
    )

    provider = st.radio("LLM Provider", options=["openai", "ollama"], horizontal=True)
    if provider == "openai":
        model_name = st.selectbox("OpenAI Model", options=["gpt-4o-mini", "gpt-4o", "gpt-4.1-mini"])
        api_key = st.text_input(
            "Session OpenAI API Key (optional)",
            type="password",
            placeholder="sk-... (overrides .env for session)",
        )
    else:
        model_name = st.text_input("Ollama Model Name", value="llama3.2")
        api_key = ""

    run_clicked = st.button("🚀 Run AI Market Analysis", type="primary", width="stretch")

    if st.session_state.history:
        st.divider()
        st.markdown("#### 🕒 Session Run History")
        for idx, item in enumerate(reversed(st.session_state.history[-5:])):
            label = f"{item['timestamp']} • {', '.join(c[:3].upper() for c in item['coin_ids'][:4])}"
            if st.button(label, key=f"hist_{idx}", width="stretch"):
                st.session_state.active_result = item
                st.rerun()


# ---------------------------------------------------------------------------
# Trigger Execution (on button click or initial load)
# ---------------------------------------------------------------------------
active_coin_ids = st.session_state.selected_coins or ["bitcoin", "ethereum", "solana"]

if run_clicked or st.session_state.active_result is None:
    with st.spinner("Streaming live CoinGecko market data & running AI intelligence pipeline..."):
        new_res = execute_analysis_pipeline(
            backend_url=backend_url,
            coin_ids=active_coin_ids,
            vs_currency=vs_currency,
            exec_mode=exec_mode,
            provider=provider,
            model_name=model_name,
            api_key=api_key,
        )
        st.session_state.active_result = new_res
        st.session_state.history.append(new_res)

res = st.session_state.active_result
coins_data: List[Dict[str, Any]] = res["market_data"]
analysis_payload: Dict[str, Any] = res["analysis_payload"]
analysis_list: List[Dict[str, Any]] = analysis_payload.get("analysis", [])
active_currency = res["vs_currency"]


# ---------------------------------------------------------------------------
# Hero Command Header
# ---------------------------------------------------------------------------
backend_pill_cls = "pill-online" if health["online"] else "pill-warn"
backend_pill_txt = (
    f"FastAPI Online • {health['latency_ms']} ms" if health["online"] else "FastAPI Offline (Hybrid Mode)"
)
is_llm_live = "FastAPI + LangChain" in res["ai_source"]
ai_pill_cls = "pill-online" if is_llm_live else "pill-cyan"

st.markdown(
    (
        f'<div class="hero-banner"><div class="hero-top"><div>'
        f'<h1 class="hero-title">CryptoPulse AI — Intelligence Terminal</h1>'
        f'<div class="hero-sub">Real-Time CoinGecko Market Telemetry &bull; FastAPI Async Gateway &bull; LangChain Structured Output (Pydantic)</div>'
        f'</div><div class="pill-row">'
        f'<span class="status-pill {backend_pill_cls}"><span class="pulse-dot"></span>{html.escape(backend_pill_txt)}</span>'
        f'<span class="status-pill {ai_pill_cls}">Engine: {html.escape(res["ai_source"])}</span>'
        f'<span class="status-pill">Updated {html.escape(res["timestamp"])}</span>'
        f'</div></div></div>'
    ),
    unsafe_allow_html=True,
)

if res.get("ai_error"):
    if exec_mode == "Live FastAPI + LLM Only":
        st.error(f"Live LLM endpoint returned an error: {res['ai_error']}")
    else:
        st.info(
            f"Live LLM fallback engaged ({res['ai_error']}). Displaying live market data with "
            "quantitative signal synthesis. Add an OpenAI key in `.env` or the sidebar to switch to GPT structured output."
        )


# ---------------------------------------------------------------------------
# Live Ticker Strip
# ---------------------------------------------------------------------------
ticker_cards_html = ['<div class="ticker-grid">']
for coin in coins_data:
    cid = coin.get("id", "")
    sym = html.escape((coin.get("symbol") or cid).upper())
    rank = coin.get("market_cap_rank") or "-"
    logo = html.escape(coin.get("image") or "")
    price = coin.get("current_price") or 0.0
    chg24 = coin.get("price_change_percentage_24h") or 0.0
    low24 = coin.get("low_24h") or price
    high24 = coin.get("high_24h") or price
    range_pct = ((price - low24) / (high24 - low24) * 100) if (high24 - low24) > 0 else 50.0
    range_pct = max(4.0, min(100.0, range_pct))
    delta_cls = "delta-up" if chg24 >= 0 else "delta-down"
    arrow = "▲" if chg24 >= 0 else "▼"
    logo_tag = f'<img src="{logo}" class="coin-logo" alt="{sym}"/>' if logo else ""

    ticker_cards_html.append(
        f'<div class="ticker-card">'
        f'<div class="ticker-head">'
        f'<div class="coin-id-wrap">{logo_tag}<span class="coin-sym">{sym}</span></div>'
        f'<span class="coin-rank">#{rank}</span>'
        f'</div>'
        f'<div class="ticker-price">{format_currency(price, active_currency)}</div>'
        f'<div class="{delta_cls}">{arrow} {chg24:+.2f}% (24h)</div>'
        f'<div class="range-track" title="24h Low–High Position: {range_pct:.0f}%">'
        f'<div class="range-fill" style="width:{range_pct:.1f}%"></div>'
        f'</div>'
        f'</div>'
    )
ticker_cards_html.append("</div>")
st.markdown("".join(ticker_cards_html), unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Executive KPI Summary Row
# ---------------------------------------------------------------------------
sentiment_counts = {"bullish": 0, "neutral": 0, "bearish": 0}
for item in analysis_list:
    s = (item.get("sentiment") or "neutral").lower()
    sentiment_counts[s] = sentiment_counts.get(s, 0) + 1

total_analyzed = max(1, len(analysis_list))
sentiment_index = round(
    (sentiment_counts["bullish"] * 100 + sentiment_counts["neutral"] * 50) / total_analyzed, 1
)
mood_label = "BULLISH" if sentiment_index >= 60 else ("BEARISH" if sentiment_index <= 40 else "NEUTRAL")

total_mcap = sum((c.get("market_cap") or 0.0) for c in coins_data)
total_vol = sum((c.get("total_volume") or 0.0) for c in coins_data)
liq_ratio = (total_vol / total_mcap * 100) if total_mcap > 0 else 0.0

top_mover = max(coins_data, key=lambda c: c.get("price_change_percentage_24h") or -999, default={})
top_sym = (top_mover.get("symbol") or "N/A").upper()
top_chg = top_mover.get("price_change_percentage_24h") or 0.0

total_latency = round(res["market_latency_ms"] + res["ai_latency_ms"], 1)

st.markdown(
    (
        '<div class="kpi-grid">'
        f'<div class="kpi-card"><div class="kpi-label">Composite AI Sentiment</div>'
        f'<div class="kpi-value">{sentiment_index:.0f} / 100</div>'
        f'<div class="kpi-sub">Regime: <b>{mood_label}</b> ({sentiment_counts["bullish"]}B / {sentiment_counts["neutral"]}N / {sentiment_counts["bearish"]}S)</div></div>'
        f'<div class="kpi-card"><div class="kpi-label">Basket Market Cap</div>'
        f'<div class="kpi-value">{format_compact_number(total_mcap)}</div>'
        f'<div class="kpi-sub">24h Vol: {format_compact_number(total_vol)} ({liq_ratio:.2f}% turnover)</div></div>'
        f'<div class="kpi-card"><div class="kpi-label">24h Top Performer</div>'
        f'<div class="kpi-value">{html.escape(top_sym)} ({top_chg:+.2f}%)</div>'
        f'<div class="kpi-sub">{format_currency(top_mover.get("current_price"), active_currency)} live spot</div></div>'
        f'<div class="kpi-card"><div class="kpi-label">Pipeline Telemetry</div>'
        f'<div class="kpi-value">{total_latency:.0f} ms</div>'
        f'<div class="kpi-sub">{len(coins_data)} assets &bull; Source: {html.escape(res["market_source"])}</div></div>'
        '</div>'
    ),
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Main Interactive Dashboard Tabs
# ---------------------------------------------------------------------------
tab_intel, tab_analytics, tab_portfolio, tab_arch = st.tabs(
    [
        "🧠 AI Intelligence Matrix",
        "📈 Market Analytics Studio",
        "💼 Portfolio & Risk Simulator",
        "🛠️ Architecture & API Inspector",
    ]
)


# === TAB 1: AI INTELLIGENCE MATRIX =========================================
with tab_intel:
    overview_left, overview_mid, overview_right = st.columns([1.15, 1.15, 1.4])
    with overview_left:
        st.markdown("##### Market Sentiment Gauge")
        st.plotly_chart(build_sentiment_gauge(sentiment_index), width="stretch", key="gauge_main")
    with overview_mid:
        st.markdown("##### Regime Distribution")
        st.plotly_chart(build_sentiment_donut(sentiment_counts), width="stretch", key="donut_main")
    with overview_right:
        st.markdown("##### Filter Intelligence Feed")
        sentiment_filter = st.radio(
            "Filter by AI Sentiment",
            options=["All", "Bullish", "Neutral", "Bearish"],
            horizontal=True,
        )
        search_query = st.text_input("Search coins or catalysts", placeholder="e.g. bitcoin, ETF, liquidity")

    st.divider()

    filtered_coins = []
    for coin in coins_data:
        matched = match_analysis_to_coin(analysis_list, coin) or {}
        sent = (matched.get("sentiment") or "neutral").lower()
        if sentiment_filter != "All" and sent != sentiment_filter.lower():
            continue
        if search_query.strip():
            blob = json.dumps({"coin": coin.get("name"), "id": coin.get("id"), "analysis": matched}).lower()
            if search_query.strip().lower() not in blob:
                continue
        filtered_coins.append((coin, matched))

    if not filtered_coins:
        st.info("No assets match the current sentiment/search filter.")
    else:
        for idx, (coin, matched) in enumerate(filtered_coins):
            cid = coin.get("id", "")
            name = coin.get("name") or cid.title()
            sym = (coin.get("symbol") or cid).upper()
            price = coin.get("current_price") or 0.0
            chg1h = coin.get("price_change_percentage_1h_in_currency") or 0.0
            chg24 = coin.get("price_change_percentage_24h") or 0.0
            chg7d = coin.get("price_change_percentage_7d_in_currency") or 0.0
            mcap = coin.get("market_cap")
            vol = coin.get("total_volume")
            logo = coin.get("image") or ""
            sentiment = (matched.get("sentiment") or "neutral").lower()
            sent_cls = f"sent-{sentiment}" if sentiment in {"bullish", "bearish", "neutral"} else "sent-neutral"
            spark_prices = (coin.get("sparkline_in_7d") or {}).get("price") or []

            with st.container(border=True):
                head_col, spark_col = st.columns([1.45, 1.0])
                with head_col:
                    logo_html = (
                        f'<img src="{html.escape(logo)}" class="coin-logo" />'
                        if logo
                        else (
                            f'<span style="display:inline-flex;align-items:center;justify-content:center;'
                            f'width:28px;height:28px;border-radius:50%;background:linear-gradient(135deg,#00F0FF,#6366F1);'
                            f'color:#060913;font-weight:800;font-size:0.7rem;">{html.escape(sym[:3])}</span>'
                        )
                    )
                    c1h_col = "#34D399" if chg1h >= 0 else "#F87171"
                    c24_col = "#34D399" if chg24 >= 0 else "#F87171"
                    c7d_col = "#34D399" if chg7d >= 0 else "#F87171"
                    card_header_html = (
                        '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:8px;">'
                        f'<div style="display:flex;align-items:center;gap:10px;">{logo_html}'
                        f'<span style="font-family:\'Space Grotesk\',sans-serif;font-size:1.25rem;font-weight:700;color:#F8FAFC;">{html.escape(name)} ({html.escape(sym)})</span>'
                        f'<span class="sentiment-badge {sent_cls}">{html.escape(sentiment.upper())}</span></div>'
                        f'<div class="mono" style="font-size:1.25rem;font-weight:700;color:#00F0FF;">{format_currency(price, active_currency)}</div></div>'
                        '<div style="display:flex;gap:16px;flex-wrap:wrap;font-size:0.8rem;color:#94A3B8;margin-bottom:10px;">'
                        f'<span>1h: <b style="color:{c1h_col};">{chg1h:+.2f}%</b></span>'
                        f'<span>24h: <b style="color:{c24_col};">{chg24:+.2f}%</b></span>'
                        f'<span>7d: <b style="color:{c7d_col};">{chg7d:+.2f}%</b></span>'
                        f'<span>MCap: <b style="color:#E2E8F0;">{format_compact_number(mcap)}</b></span>'
                        f'<span>24h Vol: <b style="color:#E2E8F0;">{format_compact_number(vol)}</b></span>'
                        '</div>'
                    )
                    st.markdown(card_header_html, unsafe_allow_html=True)
                    st.markdown(matched.get("summary", "_No AI summary returned for this asset._"))

                with spark_col:
                    st.caption("7-Day Price Trajectory (Hourly)")
                    st.plotly_chart(
                        build_sparkline_figure(
                            spark_prices,
                            is_positive=(chg7d >= 0),
                            vs_currency=active_currency,
                        ),
                        width="stretch",
                        config={"displayModeBar": False},
                        key=f"spark_{cid}_{idx}",
                    )
                    if spark_prices:
                        s_min, s_max = min(spark_prices), max(spark_prices)
                        st.caption(
                            f"7D Range: {format_currency(s_min, active_currency)} → {format_currency(s_max, active_currency)}"
                        )

                factors_col, insights_col = st.columns(2)
                with factors_col:
                    st.markdown("**🔍 Key Market Drivers**")
                    factors = matched.get("key_factors") or []
                    if not factors:
                        st.caption("No key factors available.")
                    for f in factors:
                        f_title = html.escape(str(f.get("factor", "Driver")))
                        f_impact = html.escape(str(f.get("impact", "")))
                        st.markdown(
                            f'<div class="factor-card"><div class="factor-title">{f_title}</div>'
                            f'<div class="factor-impact">{f_impact}</div></div>',
                            unsafe_allow_html=True,
                        )

                with insights_col:
                    st.markdown("**🎯 AI Predictions & Confidence**")
                    insights = matched.get("insights") or []
                    if not insights:
                        st.caption("No predictions available.")
                    for ins_idx, insight_text in enumerate(insights):
                        conf = extract_confidence(str(insight_text), default=70 + ins_idx * 4)
                        safe_text = html.escape(str(insight_text))
                        st.markdown(
                            f'<div class="insight-row">'
                            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">'
                            f'<span style="font-size:0.74rem;color:#94A3B8;font-weight:600;">SIGNAL #{ins_idx + 1}</span>'
                            f'<span class="mono" style="font-size:0.76rem;color:#22D3EE;font-weight:700;">{conf}% Confidence</span>'
                            f'</div>'
                            f'<div style="font-size:0.84rem;color:#E2E8F0;line-height:1.45;">{safe_text}</div>'
                            f'<div class="conf-bar-bg"><div class="conf-bar-fill" style="width:{conf}%"></div></div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )


# === TAB 2: MARKET ANALYTICS STUDIO ========================================
with tab_analytics:
    col_a, col_b = st.columns(2)
    with col_a:
        st.plotly_chart(
            build_normalized_performance_chart(coins_data),
            width="stretch",
            key="norm_perf",
        )
    with col_b:
        st.plotly_chart(
            build_momentum_comparison_chart(coins_data),
            width="stretch",
            key="momentum_bars",
        )

    st.plotly_chart(
        build_liquidity_bubble_chart(coins_data, analysis_list),
        width="stretch",
        key="liq_bubble",
    )

    st.markdown("##### 📊 Comparative Market Screener")
    rows_html = [
        '<table class="market-table"><thead><tr>'
        '<th>Asset</th><th>Price</th><th>1h %</th><th>24h %</th><th>7d %</th>'
        '<th>24h Low – High</th><th>Market Cap</th><th>24h Volume</th><th>AI Sentiment</th>'
        '</tr></thead><tbody>'
    ]
    for coin in coins_data:
        sym = html.escape((coin.get("symbol") or "").upper())
        name = html.escape(coin.get("name") or "")
        price = format_currency(coin.get("current_price"), active_currency)
        c1h = coin.get("price_change_percentage_1h_in_currency") or 0.0
        c24 = coin.get("price_change_percentage_24h") or 0.0
        c7d = coin.get("price_change_percentage_7d_in_currency") or 0.0
        low_h = format_currency(coin.get("low_24h"), active_currency)
        high_h = format_currency(coin.get("high_24h"), active_currency)
        mcap = format_compact_number(coin.get("market_cap"))
        vol = format_compact_number(coin.get("total_volume"))
        matched = match_analysis_to_coin(analysis_list, coin) or {}
        sent = (matched.get("sentiment") or "neutral").lower()
        sent_color = SENTIMENT_COLORS.get(sent, "#F59E0B")

        def _fmt_pct(v: float) -> str:
            clr = "#34D399" if v >= 0 else "#F87171"
            return f'<span class="mono" style="color:{clr};font-weight:600;">{v:+.2f}%</span>'

        rows_html.append(
            f"<tr>"
            f"<td><b>{name}</b> <span style='color:#94A3B8;'>({sym})</span></td>"
            f"<td class='mono'>{price}</td>"
            f"<td>{_fmt_pct(c1h)}</td>"
            f"<td>{_fmt_pct(c24)}</td>"
            f"<td>{_fmt_pct(c7d)}</td>"
            f"<td class='mono' style='font-size:0.78rem;color:#94A3B8;'>{low_h} – {high_h}</td>"
            f"<td class='mono'>{mcap}</td>"
            f"<td class='mono'>{vol}</td>"
            f"<td><span class='mono' style='color:{sent_color};font-weight:700;'>{sent.upper()}</span></td>"
            f"</tr>"
        )
    rows_html.append("</tbody></table>")
    st.markdown("".join(rows_html), unsafe_allow_html=True)


# === TAB 3: PORTFOLIO & RISK SIMULATOR =====================================
with tab_portfolio:
    st.markdown("##### 💼 Interactive Capital Allocator & AI Sentiment Tilt")
    st.caption(
        "Adjust hypothetical capital weights across your selected basket to evaluate weighted 24h/7d returns "
        "and AI-implied directional exposure."
    )

    sim_left, sim_right = st.columns([1.1, 1.2])
    with sim_left:
        total_capital = st.number_input(
            "Simulated Portfolio Capital ($)",
            min_value=500,
            max_value=10_000_000,
            value=10_000,
            step=500,
        )
        weight_mode = st.radio(
            "Allocation Strategy",
            options=["Custom Sliders", "Equal Weight", "Market-Cap Weighted"],
            horizontal=True,
        )

        raw_weights: Dict[str, float] = {}
        if weight_mode == "Equal Weight":
            for coin in coins_data:
                raw_weights[coin.get("id", "")] = 1.0
        elif weight_mode == "Market-Cap Weighted":
            for coin in coins_data:
                raw_weights[coin.get("id", "")] = float(coin.get("market_cap") or 1.0)
        else:
            for coin in coins_data:
                cid = coin.get("id", "")
                sym = (coin.get("symbol") or cid).upper()
                raw_weights[cid] = float(
                    st.slider(f"{sym} Weight", min_value=0, max_value=100, value=25, key=f"w_{cid}")
                )

        weight_sum = sum(raw_weights.values()) or 1.0
        allocations = {cid: (w / weight_sum) * total_capital for cid, w in raw_weights.items()}

    with sim_right:
        weighted_24h = 0.0
        weighted_7d = 0.0
        weighted_sentiment = 0.0

        for coin in coins_data:
            cid = coin.get("id", "")
            share = (raw_weights.get(cid, 0.0)) / weight_sum
            weighted_24h += share * (coin.get("price_change_percentage_24h") or 0.0)
            weighted_7d += share * (coin.get("price_change_percentage_7d_in_currency") or 0.0)
            matched = match_analysis_to_coin(analysis_list, coin) or {}
            sent = (matched.get("sentiment") or "neutral").lower()
            sent_val = 100.0 if sent == "bullish" else (50.0 if sent == "neutral" else 0.0)
            weighted_sentiment += share * sent_val

        pnl_24h = total_capital * (weighted_24h / 100.0)
        pnl_7d = total_capital * (weighted_7d / 100.0)

        m1, m2, m3 = st.columns(3)
        m1.metric("24h Portfolio Return", f"{weighted_24h:+.2f}%", delta=f"${pnl_24h:+,.2f}")
        m2.metric("7d Portfolio Return", f"{weighted_7d:+.2f}%", delta=f"${pnl_7d:+,.2f}")
        m3.metric(
            "AI Sentiment Score",
            f"{weighted_sentiment:.0f} / 100",
            delta="Bullish Tilt" if weighted_sentiment >= 60 else ("Bearish Tilt" if weighted_sentiment <= 40 else "Balanced"),
        )

        st.plotly_chart(
            build_portfolio_allocation_chart(allocations, coins_data),
            width="stretch",
            key="port_donut",
        )


# === TAB 4: ARCHITECTURE & LIVE API INSPECTOR ==============================
with tab_arch:
    st.markdown("##### 🏗️ End-to-End Engineering Architecture")
    st.markdown(
        (
            '<div class="arch-flow">'
            '<div class="arch-node"><div class="arch-step">01 • Presentation</div><div class="arch-name">Streamlit Terminal</div><div class="arch-desc">Interactive controls, Plotly analytics &amp; portfolio simulator</div></div>'
            '<div class="arch-node"><div class="arch-step">02 • API Gateway</div><div class="arch-name">FastAPI Async</div><div class="arch-desc"><code>/crypto/markets</code> &amp; <code>/crypto/insights</code> with TTL cache</div></div>'
            '<div class="arch-node"><div class="arch-step">03 • Market + LLM</div><div class="arch-name">CoinGecko + LangChain</div><div class="arch-desc">Live spot metrics piped into structured LLM prompt</div></div>'
            '<div class="arch-node"><div class="arch-step">04 • Validation</div><div class="arch-name">Pydantic v2 Schema</div><div class="arch-desc">Strict <code>CryptoAnalysisResponse</code> typed JSON contract</div></div>'
            '</div>'
        ),
        unsafe_allow_html=True,
    )

    exp_col1, exp_col2 = st.columns(2)
    md_report = build_markdown_report(
        coins_data=coins_data,
        analysis_payload=analysis_payload,
        source_mode=res["ai_source"],
        vs_currency=active_currency,
    )
    with exp_col1:
        st.download_button(
            "📄 Download Executive Markdown Brief",
            data=md_report,
            file_name="cryptopulse_ai_brief.md",
            mime="text/markdown",
            width="stretch",
        )
    with exp_col2:
        st.download_button(
            "📦 Download Structured JSON Payload",
            data=json.dumps(analysis_payload, indent=2),
            file_name="cryptopulse_analysis.json",
            mime="application/json",
            width="stretch",
        )

    st.divider()
    req_col, resp_col = st.columns(2)
    with req_col:
        st.markdown("##### Outbound Request (`POST /crypto/insights`)")
        st.json(res["request_payload"])
        with st.expander("Raw CoinGecko Market Telemetry"):
            trimmed_preview = [
                {k: v for k, v in c.items() if k != "sparkline_in_7d"} for c in coins_data
            ]
            st.json(trimmed_preview)

    with resp_col:
        st.markdown("##### Validated Response (`CryptoAnalysisResponse`)")
        st.json(analysis_payload)
