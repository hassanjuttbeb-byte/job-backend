"""Jobs route examples and health for jobs domain."""

from fastapi import APIRouter

from app.models.schemas import JobResult

router = APIRouter()


@router.get("/jobs/sample", response_model=list[JobResult])
async def sample_jobs() -> list[JobResult]:
    """Return sample jobs placeholder."""
    # TODO: Replace with database-backed job records endpoint.
    return [
        JobResult(
            title="Backend Python Engineer",
            company="Example Corp",
            url="https://example.com/jobs/backend-python-engineer",
            location="Remote",
            score=0.0,
            reason="Sample response",
        )
    ]
