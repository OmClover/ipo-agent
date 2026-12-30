from langchain_tavily import TavilySearch

from app.config import TAVILY_API_KEY


def search_web(query: str) -> dict:
    if not TAVILY_API_KEY:
        raise RuntimeError("TAVILY_API_KEY is missing. Add it to your local .env file.")
    tool = TavilySearch(
        tavily_api_key=TAVILY_API_KEY,
        max_results=8,
        topic="general",
        include_answer=True,
        include_raw_content=True,
    )
    return tool.invoke({"query": query})
