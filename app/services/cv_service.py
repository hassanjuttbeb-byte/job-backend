"""CV processing service for parse/chunk/index operations."""

from app.rag.chunker import chunk_text
from app.rag.parser import extract_text
from app.rag.retriever import get_vectorstore


def process_cv_file(file_path: str) -> dict[str, int]:
    """
    Parse CV text, chunk it, and add to vector store.

    TODO: Add metadata strategy (candidate ID, section tags, timestamps).
    """
    text = extract_text(file_path=file_path)
    chunks = chunk_text(text=text)
    vectorstore = get_vectorstore()
    if chunks:
        vectorstore.add_texts(chunks)
    return {"chars": len(text), "chunks": len(chunks)}
