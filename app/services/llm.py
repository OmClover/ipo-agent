from langchain_openrouter import ChatOpenRouter

from app.config import OPENROUTER_API_KEY, OPENROUTER_MODEL


def get_llm():
    if not OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is missing. Add it to your local .env file.")
    return ChatOpenRouter(
        model=OPENROUTER_MODEL,
        api_key=OPENROUTER_API_KEY,
        temperature=0,
        max_tokens=8192,
        max_retries=2,
        app_title="AI IPO Discovery Agent",
    )
