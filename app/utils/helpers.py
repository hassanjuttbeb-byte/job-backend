"""General helper utilities for backend modules."""

from pathlib import Path


def ensure_directory(path: str) -> Path:
    """Create directory if missing and return Path object."""
    directory = Path(path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory
