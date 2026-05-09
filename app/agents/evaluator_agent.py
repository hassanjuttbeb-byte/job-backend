"""Evaluator agent for scoring and reasoning over job fit."""

import re

from app.models.schemas import JobResult


def _tokenize(text: str) -> set[str]:
    """Tokenize into lowercase alpha-numeric keywords."""
    return {token for token in re.findall(r"[a-z0-9+#.]+", text.lower()) if len(token) > 2}


def evaluate_jobs(cv_text: str, jobs: list[JobResult]) -> list[JobResult]:
    """
    Score and annotate jobs with lightweight placeholder logic.

    TODO: Replace with LLM + retrieval-grounded evaluator and richer reasoning trace.
    """
    cv_tokens = _tokenize(cv_text)
    evaluated: list[JobResult] = []

    for job in jobs:
        combined_job_text = f"{job.title} {job.company} {job.location or ''}"
        job_tokens = _tokenize(combined_job_text)
        overlap = cv_tokens.intersection(job_tokens)
        overlap_ratio = (len(overlap) / max(len(job_tokens), 1)) if cv_tokens else 0.0
        score = 0.35 + min(0.55, overlap_ratio)

        if score >= 0.75:
            reason = "Strong keyword overlap with your CV profile."
        elif score >= 0.6:
            reason = "Moderate alignment with your CV skills and experience."
        elif score >= 0.45:
            reason = "Partial alignment; consider tailoring your application."
        else:
            reason = "Low alignment based on available CV keywords."

        evaluated.append(
            JobResult(
                title=job.title,
                company=job.company,
                url=job.url,
                location=job.location,
                score=round(min(score, 0.95), 2),
                reason=reason,
            )
        )

    return sorted(evaluated, key=lambda item: item.score or 0.0, reverse=True)
