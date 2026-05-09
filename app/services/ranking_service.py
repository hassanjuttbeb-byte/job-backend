"""Service layer for search + ranking orchestration."""

import re
from urllib.parse import urlparse

from app.agents.search_agent import run_job_search
from app.models.schemas import JobResult

JOB_INTENT_KEYWORDS = {
    "job",
    "jobs",
    "hiring",
    "career",
    "position",
    "opening",
    "vacancy",
    "apply",
}
NOISE_KEYWORDS = {"resume", "cv", "example", "coursera", "quora", "youtube", "tutorial"}


def _derive_company(item: dict) -> str:
    site_name = (item.get("site_name") or "").strip()
    if site_name:
        return site_name
    domain = urlparse(item.get("url", "")).netloc.replace("www.", "").strip()
    return domain or "Unknown company"


def _derive_location(item: dict) -> str:
    for key in ("location", "city", "country"):
        value = (item.get(key) or "").strip()
        if value:
            return value
    content = f"{item.get('title', '')} {item.get('content', '')}"
    lower_content = content.lower()
    if "hybrid" in lower_content:
        return "Hybrid"
    if "on-site" in lower_content or "onsite" in lower_content:
        return "On-site"
    # Common location cues seen in unstructured job snippets.
    geo_pattern = re.search(
        r"\b(karachi|lahore|islamabad|dubai|riyadh|london|berlin|toronto|new york|san francisco|"
        r"united states|usa|uk|germany|canada|pakistan|saudi arabia|uae)\b",
        lower_content,
    )
    if geo_pattern:
        return geo_pattern.group(1).title()
    if "remote" in content:
        return "Remote"
    return "Not specified"


def _is_job_like(item: dict) -> bool:
    combined = f"{item.get('title', '')} {item.get('content', '')} {item.get('url', '')}".lower()
    has_job_signal = any(keyword in combined for keyword in JOB_INTENT_KEYWORDS)
    has_noise_signal = any(keyword in combined for keyword in NOISE_KEYWORDS)
    return has_job_signal and not has_noise_signal


def _has_specific_location(item: dict) -> bool:
    """Allow only results with explicit location or clear remote signal."""
    return _derive_location(item) != "Not specified"


def rank_jobs(query: str, top_k: int = 5) -> list[JobResult]:
    """
    Retrieve raw job postings and map to API schema.

    TODO: Add deduplication, source weighting, freshness scoring.
    """
    normalized_query = f"{query} software engineer hiring openings apply now remote hybrid onsite"
    raw_results = run_job_search(query=normalized_query, max_results=max(top_k * 3, 10))
    ranked: list[JobResult] = []

    filtered_results = [
        item for item in raw_results if _is_job_like(item) and _has_specific_location(item)
    ]
    for item in filtered_results[:top_k]:
        ranked.append(
            JobResult(
                title=item.get("title", "Unknown role"),
                company=_derive_company(item),
                url=item.get("url", ""),
                location=_derive_location(item),
                score=None,
                reason=None,
            )
        )

    return ranked
