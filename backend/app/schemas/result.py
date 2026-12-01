from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

from app.schemas.scheme import BenefitInfo, ReviewTrust, SourceInfo

EligibilityStatus = Literal["eligible", "maybe", "not_eligible"]


class SchemeMatchResult(BaseModel):
    scheme_id: str
    scheme_name: str
    level: Literal["central", "state", "district"]
    state: str | None = None
    status: EligibilityStatus
    matched_reasons: list[str] = []
    failed_reasons: list[str] = []
    missing_fields: list[str] = []
    benefit: BenefitInfo
    source: SourceInfo
    trust: ReviewTrust


class MatchResponse(BaseModel):
    eligible: list[SchemeMatchResult]
    maybe: list[SchemeMatchResult]
    not_eligible: list[SchemeMatchResult]
