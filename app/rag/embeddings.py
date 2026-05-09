"""Embedding model setup for vector indexing and retrieval."""

from langchain_huggingface import HuggingFaceEmbeddings


def get_embedding_model() -> HuggingFaceEmbeddings:
    """Initialize and return a HuggingFace embedding model."""
    # TODO: Make model name configurable by environment per deployment target.
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
