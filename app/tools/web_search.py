from langchain_tavily import TavilySearch
from app.config import TAVILY_API_KEY


def search_web(query: str) -> dict:
    if not TAVILY_API_KEY:
        raise ValueError("TAVILY_API_KEY is missing in .env")
    search_tool = TavilySearch(
        tavily_api_key=TAVILY_API_KEY,
        max_results=8,
        topic="general",
        include_answer=True,
        include_raw_content=False,
    )
    return search_tool.invoke({"query": query})
