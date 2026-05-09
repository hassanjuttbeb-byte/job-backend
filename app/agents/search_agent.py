"""Search agent for external job discovery."""

from app.tools.tavily_tool import search_web_jobs


def run_job_search(query: str, max_results: int = 5) -> list[dict]:
    """
    Execute web search for jobs via Tavily.

    TODO: Add fallback providers and result normalization strategy.
    """
    return search_web_jobs(query=query, max_results=max_results)
