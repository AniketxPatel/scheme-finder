from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.core.config import load_rag_chunks, load_schemes
from app.schemas.scheme import RagChunk, Scheme, SchemeDetail

router = APIRouter(prefix="/schemes", tags=["schemes"])


@router.get("", response_model=list[Scheme])
def list_schemes(level: str | None = None, state: str | None = None) -> list[Scheme]:
    schemes = load_schemes()
    if level:
        schemes = [s for s in schemes if s.level == level.lower()]
    if state:
        schemes = [s for s in schemes if (s.state or "").lower() == state.lower()]
    return schemes


@router.get("/{scheme_id}", response_model=SchemeDetail)
def get_scheme(scheme_id: str) -> SchemeDetail:
    for scheme in load_schemes():
        if scheme.id == scheme_id:
            return SchemeDetail.from_scheme(scheme)
    raise HTTPException(status_code=404, detail="Scheme not found")


@router.get("/{scheme_id}/chunks", response_model=list[RagChunk])
def get_scheme_chunks(scheme_id: str, language: str | None = None) -> list[RagChunk]:
    chunks = [c for c in load_rag_chunks() if c.scheme_id == scheme_id]
    if language:
        chunks = [c for c in chunks if c.language == language.lower()]
    return chunks
