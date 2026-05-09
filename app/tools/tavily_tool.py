"""Tavily integration helpers."""

import os

from tavily import TavilyClient


def search_web_jobs(query: str, max_results: int = 5) -> list[dict]:
    """Search web for job postings using Tavily API."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        # TODO: Centralize secrets validation with startup checks.
        return []

    client = TavilyClient(api_key=api_key)
    response = client.search(query=query, max_results=max_results)
    return response.get("results", [])
