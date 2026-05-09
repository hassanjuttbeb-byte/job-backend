"""LLM-powered CV analysis service."""

import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from groq import Groq

from app.models.schemas import CVAnalysis


def _build_prompt(cv_text: str) -> str:
    """Create a strict JSON prompt for CV analysis."""
    return f"""
You are an expert technical recruiter and career analyst.
Analyze the CV text and return only valid JSON with this exact schema:
{{
  "skills": ["..."],
  "experience": "...",
  "education": "...",
  "job_roles": ["..."],
  "summary": "..."
}}

Rules:
- skills: include technical skills and tools only.
- experience: concise years/domain experience statement.
- education: concise education summary from CV.
- job_roles: suitable job titles based on profile.
- summary: professional summary in 2-4 lines.
- Do not include markdown, code fences, or extra keys.

CV TEXT:
{cv_text}
""".strip()


def _normalize_analysis(payload: dict[str, Any]) -> CVAnalysis:
    """Normalize model output into validated schema."""
    skills = payload.get("skills", [])
    job_roles = payload.get("job_roles", [])
    return CVAnalysis(
        skills=[str(item).strip() for item in skills if str(item).strip()],
        experience=str(payload.get("experience", "")).strip(),
        education=str(payload.get("education", "")).strip(),
        job_roles=[str(item).strip() for item in job_roles if str(item).strip()],
        summary=str(payload.get("summary", "")).strip(),
    )


def analyze_cv_text(cv_text: str) -> CVAnalysis:
    """
    Analyze CV text using Groq and return structured insights.

    Raises RuntimeError for configuration or provider failures.
    """
    if not cv_text.strip():
        raise ValueError("CV text is empty after parsing.")

    # Load .env by absolute path to avoid cwd-dependent failures.
    env_path = Path(__file__).resolve().parents[2] / ".env"
    load_dotenv(dotenv_path=env_path)

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured.")

    base_url = os.getenv("GROQ_BASE_URL")
    client = Groq(api_key=api_key, base_url=base_url) if base_url else Groq(api_key=api_key)

    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You extract structured hiring insights from CVs."},
                {"role": "user", "content": _build_prompt(cv_text=cv_text)},
            ],
            temperature=0.2,
            response_format={"type": "json_object"},
        )
        content = completion.choices[0].message.content or "{}"
        parsed = json.loads(content)
        return _normalize_analysis(parsed)
    except json.JSONDecodeError as exc:
        raise RuntimeError("Failed to decode structured response from Groq.") from exc
    except Exception as exc:
        error_message = str(exc)
        if "401" in error_message or "Unauthorized" in error_message.lower():
            raise RuntimeError(
                "Groq authentication failed. Verify GROQ_API_KEY and account status."
            ) from exc
        if "base_url" in error_message.lower() or "connection" in error_message.lower():
            raise RuntimeError(
                "Groq connection failed. Check network and optional GROQ_BASE_URL."
            ) from exc
        raise RuntimeError(f"Groq CV analysis request failed: {error_message}") from exc
