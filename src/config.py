"""Application defaults. Keep model data and local notes outside Git."""

import os
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DOCUMENTS_DIR = str(DATA_DIR / "documents")
VECTOR_DB_DIR = str(DATA_DIR / "vector_db")
CHUNK_SIZE = 512
CHUNK_OVERLAP = 50
COLLECTION_NAME = "devdocs_collection"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
LLM_MODEL = os.getenv("OLLAMA_MODEL", "llama3:8b")
