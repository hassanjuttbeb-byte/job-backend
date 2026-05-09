"""Upload route for CV ingestion."""

from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.models.schemas import UploadResponse
from app.rag.parser import extract_text
from app.services.cv_analysis_service import analyze_cv_text
from app.services.cv_profile_store import save_latest_cv_profile

router = APIRouter()

UPLOAD_DIR = Path("uploads")
ALLOWED_EXTENSIONS = {".pdf", ".docx"}


@router.post("/upload-cv", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_cv(file: UploadFile = File(...)) -> UploadResponse:
    """Upload CV, parse text, and return LLM-based analysis."""
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Only PDF and DOCX are supported.",
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid4().hex}_{Path(file.filename or 'cv').name}"
    destination = UPLOAD_DIR / safe_name

    content = await file.read()
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    destination.write_bytes(content)

    try:
        # Parse uploaded CV content into raw text.
        cv_text = extract_text(str(destination))
        # Analyze parsed text with Groq and return structured fields.
        analysis = analyze_cv_text(cv_text=cv_text)
        # Persist latest analyzed profile for personalized search endpoint.
        save_latest_cv_profile(analysis=analysis)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unexpected error while processing CV upload.",
        ) from exc

    return UploadResponse(filename=Path(file.filename or safe_name).name, analysis=analysis)
