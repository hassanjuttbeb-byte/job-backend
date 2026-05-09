"""Search route for JobScout AI workflows."""

from fastapi import APIRouter

from app.models.schemas import JobResult, SearchRequest, SearchResponse
from app.services.cv_profile_store import load_latest_cv_profile
from app.services.ranking_service import rank_jobs
from app.services.scoring_service import score_jobs_for_cv

router = APIRouter()


@router.post("/search-jobs", response_model=SearchResponse)
async def search_jobs(payload: SearchRequest) -> SearchResponse:
    """Search jobs then rank/score them with service-layer workflows."""
    ranked = rank_jobs(query=payload.query, top_k=payload.top_k)
    profile = load_latest_cv_profile()
    cv_context = ""
    if profile:
        cv_context = " ".join(
            [
                " ".join(profile.skills),
                " ".join(profile.job_roles),
                profile.experience,
                profile.summary,
            ]
        )
    scored = score_jobs_for_cv(cv_text=cv_context, jobs=ranked)
    results = [JobResult(**item.model_dump()) for item in scored]
    return SearchResponse(query=payload.query, results=results)
