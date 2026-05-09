"""ChromaDB retriever configuration."""

from pathlib import Path

from langchain_chroma import Chroma

from app.rag.embeddings import get_embedding_model

VECTOR_DIR = Path("app/vectorstore/chroma_db")
COLLECTION_NAME = "jobscout_cv_chunks"


def get_vectorstore() -> Chroma:
    """Create or load persistent Chroma vector store."""
    VECTOR_DIR.mkdir(parents=True, exist_ok=True)
    embedding_model = get_embedding_model()
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embedding_model,
        persist_directory=str(VECTOR_DIR),
    )


def get_retriever(k: int = 5):
    """Return a retriever for semantic search over indexed CV chunks."""
    vectorstore = get_vectorstore()
    return vectorstore.as_retriever(search_kwargs={"k": k})
