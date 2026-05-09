"""Service wrapper around evaluator agent."""

from app.agents.evaluator_agent import evaluate_jobs
from app.models.schemas import JobResult


def score_jobs_for_cv(cv_text: str, jobs: list[JobResult]) -> list[JobResult]:
    """
    Score and annotate ranked jobs against CV content.

    TODO: Feed CV text from retrieval chain and evaluator prompt templates.
    """
    return evaluate_jobs(cv_text=cv_text, jobs=jobs)
