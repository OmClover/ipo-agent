# AI IPO Discovery & Evaluation Agent

A Streamlit and LangGraph starter application for discovering Indian IPOs and producing source-grounded fundamental summaries.

## Features

- Search for Indian IPOs that appear to be open for subscription.
- Include Mainboard and SME issues.
- Extract IPO details and source URLs.
- Analyse financial fundamentals, valuation, risks and data gaps.
- Calculate a transparent weighted screening score in Python.
- Display up to three positives and three negatives.
- Export scan results as JSON.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Add `OPENROUTER_API_KEY` and `TAVILY_API_KEY` to `.env`.

## Run

```bash
streamlit run app/main.py
```

## Data and scoring limitations

- Discovery currently uses Tavily web search and LLM extraction; it is not a guaranteed complete or real-time NSE/BSE feed.
- Verify subscription status, dates, price bands and issue size against NSE/BSE and issuer documents.
- The LLM must use null for missing financial data. It must not invent financial numbers.
- Scores are screening outputs, not validated predictors of IPO returns or listing gains.
- This starter is not investment advice and does not place trades.
