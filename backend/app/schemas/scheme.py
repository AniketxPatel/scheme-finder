from __future__ import annotations

from datetime import date
from typing import Any, Literal

from pydantic import BaseModel, Field, HttpUrl, model_validator


class SourceInfo(BaseModel):
    url: HttpUrl
    last_verified_at: date
    language: str = "en"
    status: Literal["active", "closed", "suspended", "unknown"] = "active"

class ReviewTrust(BaseModel):
    trust_label: Literal["verified_by_reviewer", "auto_extracted_unreviewed"]
    reviewed_by: str | None = None
    reviewed_at: date | None = None
    source_changed_later: bool = False


class RuleNode(BaseModel):
    """Composable deterministic eligibility rule tree (all / any / not / leaf predicate)."""

    all: list[RuleNode] | None = None
    any: list[RuleNode] | None = None
    not_: RuleNode | None = Field(default=None, alias="not")
    field: str | None = None
    op: Literal["eq", "neq", "gt", "gte", "lt", "lte", "in", "not_in", "contains"] | None = None
    value: Any = None
    reason: str | None = None

    model_config = {"populate_by_name": True}

    @model_validator(mode="after")
    def check_node_shape(self) -> RuleNode:
        branches = [self.all is not None, self.any is not None, self.not_ is not None]
        is_leaf = self.field is not None and self.op is not None
        if sum(branches) + int(is_leaf) != 1:
            raise ValueError("RuleNode must specify exactly one of: all, any, not, or (field + op)")
        return self


class BenefitInfo(BaseModel):
    summary: str | None = None
    amount: str | None = None
    documents_required: list[str] = Field(default_factory=list)
    how_to_apply: str | None = None
    application_url: HttpUrl | None = None
    deadline_or_renewal: str | None = None


class Scheme(BaseModel):
    id: str
    name: str
    level: Literal["central", "state", "district"]
    state: str | None = None
    district: str | None = None
    category: str
    short_description: str | None = None
    eligibility_summary: str | None = None
    source: SourceInfo
    eligibility_rules: RuleNode
    benefit: BenefitInfo
    trust: ReviewTrust


class SchemeDetail(BaseModel):
    """Consistent single-scheme detail view; never hides missing fields."""

    id: str
    name: str
    category: str
    level: Literal["central", "state", "district"]
    jurisdiction: str | None = None
    short_description: str | None = None
    benefit_summary: str | None = None
    benefit_amount: str | None = None
    eligibility_summary: str | None = None
    documents_required: list[str] = Field(default_factory=list)
    how_to_apply: str | None = None
    application_url: HttpUrl | None = None
    official_source_url: HttpUrl
    last_verified_at: date
    review_status: Literal["verified_by_reviewer", "auto_extracted_unreviewed"]
    missing_fields: list[str] = Field(default_factory=list)

    @classmethod
    def from_scheme(cls, scheme: Scheme) -> SchemeDetail:
        if scheme.level == "central":
            jurisdiction: str | None = "All India"
        elif scheme.level == "district":
            parts = [p for p in (scheme.district, scheme.state) if p]
            jurisdiction = ", ".join(parts) if parts else None
        else:
            jurisdiction = scheme.state

        missing: list[str] = []
        checks = {
            "jurisdiction": jurisdiction,
            "short_description": scheme.short_description,
            "benefit_summary": scheme.benefit.summary,
            "eligibility_summary": scheme.eligibility_summary,
            "documents_required": scheme.benefit.documents_required,
            "how_to_apply": scheme.benefit.how_to_apply,
        }
        for key, val in checks.items():
            if val is None or val == [] or (isinstance(val, str) and not val.strip()):
                missing.append(key)

        return cls(
            id=scheme.id,
            name=scheme.name,
            category=scheme.category,
            level=scheme.level,
            jurisdiction=jurisdiction,
            short_description=scheme.short_description,
            benefit_summary=scheme.benefit.summary,
            benefit_amount=scheme.benefit.amount,
            eligibility_summary=scheme.eligibility_summary,
            documents_required=scheme.benefit.documents_required,
            how_to_apply=scheme.benefit.how_to_apply,
            application_url=scheme.benefit.application_url,
            official_source_url=scheme.source.url,
            last_verified_at=scheme.source.last_verified_at,
            review_status=scheme.trust.trust_label,
            missing_fields=missing,
        )


class RagChunk(BaseModel):
    id: str
    scheme_id: str
    section: str
    language: str = "en"
    citation_ref: str
    last_updated_at: date
    text: str
