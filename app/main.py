"""FastAPI application entrypoint for JobScout AI backend."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH)

from app.routes.jobs import router as jobs_router
from app.routes.search import router as search_router
from app.routes.upload import router as upload_router

app = FastAPI(
    title="JobScout AI Backend",
    description="Production-ready modular backend for AI-powered job discovery.",
    version="0.1.0",
)

# TODO: Tighten CORS configuration to trusted frontend origins in production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload_router, prefix="/api", tags=["upload"])
app.include_router(search_router, prefix="/api", tags=["search"])
app.include_router(jobs_router, prefix="/api", tags=["jobs"])


@app.get("/", summary="Health check")
async def root_health() -> dict[str, str]:
    """Simple root route to verify service availability."""
    return {"status": "ok", "service": "JobScout AI Backend"}
