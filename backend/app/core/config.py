from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from app.schemas.scheme import RagChunk, Scheme

# shortcut: load curated JSON from data/ until PostgreSQL + pgvector is wired in Phase 2.
DATA_DIR = Path(__file__).resolve().parents[3] / "data"


@lru_cache(maxsize=1)
def load_schemes() -> list[Scheme]:
    raw = json.loads((DATA_DIR / "schemes.json").read_text(encoding="utf-8"))
    return [Scheme.model_validate(item) for item in raw]


@lru_cache(maxsize=1)
def load_rag_chunks() -> list[RagChunk]:
    raw = json.loads((DATA_DIR / "rag_chunks.json").read_text(encoding="utf-8"))
    return [RagChunk.model_validate(item) for item in raw]
