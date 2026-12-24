> 🚀 **free trading signals — daily picks** — [start here](https://194-242-56-10.sslip.io/m/gh)

# 📈 CryptoPulse AI — Cryptocurrency Market Intelligence Terminal

## Real-Time Crypto Analytics & AI Market Intelligence System

An AI-powered cryptocurrency market intelligence platform that fetches live CoinGecko market data and delivers structured LLM-driven technical and sentiment insights through an interactive dashboard.

The system combines:

- A high-performance backend built with Python and FastAPI
- Structured AI market analysis powered by LangChain & LLMs
- An interactive real-time terminal UI built with Streamlit

---

# 📌 Project Overview

Cryptocurrency markets move rapidly based on:

- Real-time price action and trading volume
- 24-hour and 7-day momentum shifts
- Market capitalization and liquidity rankings
- Macro market sentiment and volatility

This system tracks live market metrics and generates structured, easy-to-read AI intelligence reports for selected cryptocurrencies.

The intelligence report is generated using:

- Live CoinGecko API market feeds
- Structured Pydantic data schemas (`crypto_models.py`)
- LangChain LLM reasoning pipelines
- Custom UI rendering components (`ui_engine.py`)

---

# 🎯 Project Objectives

The objectives of this system are:

- Monitor real-time cryptocurrency prices and market metrics
- Generate structured AI-powered market analysis and risk insights
- Provide a clean, responsive market intelligence terminal
- Eliminate manual multi-tab market research
- Deliver consistent, schema-validated AI outputs

---

# 🧠 AI & Backend Architecture

## Core Intelligence Engine

### FastAPI + LangChain Structured Output

The system uses a decoupled FastAPI and LangChain pipeline because:

- Separates data ingestion and LLM reasoning from the frontend UI
- Enforces strict JSON/Pydantic schemas via `crypto_models.py` for reliable outputs
- Handles real-time CoinGecko API requests asynchronously
- Supports modular prompt and model upgrades

---

# 🔍 Data & Analysis Pipeline

The platform processes multiple layers of market intelligence.

## Live Market Data Features

Includes:

- Current Price (USD)
- 24h Price Change (%)
- 24h High & Low Range
- Market Capitalization & Rank
- 24h Trading Volume
- Circulating & Total Supply

---

## Structured AI Market Insights

Raw market numbers are transformed into structured intelligence blocks:

- Market Trend & Momentum Summary
- Volatility & Risk Level Assessment
- Key Support / Resistance Context
- Short-Term Outlook & Actionable Takeaways

---

## Schema Validation & Data Reliability

The intelligence pipeline prevents malformed LLM responses by:

- Validating all API payloads and AI outputs using Pydantic models (`crypto_models.py`)
- Sanitizing missing or rate-limited API fields before analysis
- Separating UI presentation logic (`ui_engine.py`) from backend inference (`main.py`)

---

# 🏗 System Architecture

```text
User
 ↓
Streamlit Terminal Interface (app.py + ui_engine.py)
 ↓
FastAPI Backend Service (main.py)
 ↓
CoinGecko Live Market API
 ↓
Pydantic Data Validation (crypto_models.py)
 ↓
LangChain Structured LLM Analysis
 ↓
Real-Time Market Intelligence Report
```

---

# 🖥 User Interface (Streamlit)

The frontend terminal was developed using:

## Streamlit + Custom UI Engine

The UI allows users to explore live crypto data and trigger AI analysis effortlessly.

Users can:

- Search and select top cryptocurrencies
- View live price cards, volume metrics, and market trends
- Generate on-demand AI market intelligence briefs
- Inspect structured risk and sentiment breakdowns

---

# ✨ UI Features

## Market Control Panel

The user can interact with:

- Coin / Token selector
- Live market metric cards
- Currency & timeframe indicators
- One-click AI analysis trigger

---

## Intelligence Generation Process

The application:

1. Receives user coin selection in Streamlit (`app.py`)
2. Sends request to the FastAPI backend (`main.py`)
3. Fetches real-time market data from CoinGecko
4. Validates structures via `crypto_models.py`
5. Runs LangChain structured LLM analysis
6. Renders formatted cards via `ui_engine.py`

---

## Output

The application displays:

- Live price & 24h performance indicators
- Structured AI market summary
- Risk and volatility classification
- Key market drivers

---

# 🛠 Technology Stack

## Programming

- Python

## Backend & API

- FastAPI
- Uvicorn
- CoinGecko API

## AI & Data Modeling

- LangChain
- Pydantic

## Frontend & UI Engine

- Streamlit
- Custom UI Rendering (`ui_engine.py`)

## Automation & Tools

- PowerShell (`start_dashboard.ps1`)
- Visual Studio Code

---

# 📂 Project Structure

```text
CryptoPulse-AI/
│
├── .streamlit/
│     Streamlit configuration & theme settings
│
├── app.py
│     Main Streamlit frontend dashboard
│
├── main.py
│     FastAPI backend server & CoinGecko/LLM endpoints
│
├── crypto_models.py
│     Pydantic schemas for market data & structured AI outputs
│
├── ui_engine.py
│     Modular UI components and dashboard layout helpers
│
├── start_dashboard.ps1
│     One-click PowerShell script to launch backend & frontend
│
├── .env.example
│     Environment variable template for API keys
│
├── requirements.txt
│     Project dependencies
│
└── README.md
```

---

# ⚙ Installation

## 1. Install dependencies

```bash
pip install -r requirements.txt
```

## 2. Configure environment variables

Copy `.env.example` to `.env` and add your LLM / API keys:

```bash
cp .env.example .env
```

---

# ▶ Run Application

## Option 1: Quick Start (PowerShell)

```powershell
.\start_dashboard.ps1
```

## Option 2: Manual Start

Start the FastAPI backend:

```bash
uvicorn main:app --reload
```

Start the Streamlit frontend:

```bash
streamlit run app.py
```

The application will open in your browser.

---

# 🔄 System Workflow

```text
CoinGecko Live Market Data
        ↓
FastAPI Ingestion Endpoint
        ↓
Pydantic Schema Validation
        ↓
LangChain Prompt & LLM Reasoning
        ↓
Structured Intelligence Payload
        ↓
Streamlit UI Engine
        ↓
Real-Time Market Terminal Output
```

---

# 📊 System Evaluation

The platform performance is evaluated using:

## Response Latency

Measures end-to-end API fetch + LLM inference turnaround time.

---

## Schema Compliance

Verifies 100% structured JSON/Pydantic output validity without parsing errors.

---

## Data Freshness

Ensures real-time synchronization with CoinGecko market snapshots.

---

# 🌐 Repository Visibility

This is a **Public Repository**.

The source code, FastAPI backend, Pydantic schemas, and Streamlit UI engine are open for portfolio review and demonstration.

---

# 🚀 Future Improvements

Future upgrades:

- Historical candlestick & technical indicator charts (RSI, MACD)
- Multi-coin portfolio comparison mode
- Real-time news & social sentiment aggregation
- Automated price & volatility alerts
- Cloud deployment with Docker
- User watchlists and authentication

---

# 👨‍💻 Developed By

 FastAPI + LangChain + Streamlit Application Built ❤️ by <a href="https://github.com/IleeshaUdari"><strong>M.G.Ileesha Udari Sasmitha</strong></a>


---

### 📡 Follow

free trading signals — daily picks → https://194-242-56-10.sslip.io/m/gh
