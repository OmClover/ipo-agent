# AI IPO Discovery & Evaluation Agent

A Streamlit application that searches for Indian Mainboard and SME IPOs that appear open for subscription, then produces source-grounded fundamental summaries and a transparent screening score.

## Features

- One-click discovery scan for Indian Mainboard and SME IPOs.
- Search-based discovery through Tavily.
- LLM-assisted extraction and fundamental analysis through OpenRouter.
- Deterministic weighted score calculated in Python (0–100).
- Up to three positives and three negatives per IPO.
- Data coverage indicator and explicit missing-data notes.
- Source references and JSON export.

## Architecture

```text
Streamlit UI
    |
LangGraph workflow
    |-- Discovery node
    |     |-- Tavily search
    |     |-- OpenRouter extraction
    |     |-- Date and source validation
    |
    |-- Analysis node
          |-- OpenRouter fundamental analysis
          |-- Python weighted scoring
    |
Dashboard + JSON export
```

## Setup

Python 3.10+ is recommended.

```bash
git clone https://github.com/OmClover/ipo-agent.git
cd ipo-agent
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Add your own keys to the local `.env` file:

```env
OPENROUTER_API_KEY=your_openrouter_key
OPENROUTER_MODEL=nvidia/nemotron-3.5-lightning:free
TAVILY_API_KEY=your_tavily_key
APP_NAME=AI IPO Discovery Agent
```

Never commit `.env` or put real keys in `.env.example`.

## Run

```bash
streamlit run app/main.py
```

## Scoring model

| Category | Weight |
|---|---:|
| Growth | 20% |
| Profitability | 15% |
| Debt health | 15% |
| Returns (ROE/ROCE) | 10% |
| Valuation | 20% |
| Cash flow | 10% |
| Management | 10% |

The Python scoring service ignores missing categories and reports coverage. Scores are marked “Insufficient data” when less than 50% of the weighting is supported by data.

## Important limitations

- IPO discovery uses web search and LLM extraction. It is not a guaranteed complete or real-time exchange feed.
- Current-open validation requires parseable opening and closing dates and a source URL, but search snippets can still be wrong. Verify issue status and dates on NSE/BSE and the issuer's RHP.
- Fundamental analysis quality depends on source availability. The app must not treat missing data as zero.
- The score is a screening aid, not a validated predictor of IPO performance or listing gains.
- This application does not provide investment advice or execute trades.
