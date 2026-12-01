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
    summary: str
    amount: str | None = None
    documents_required: list[str]
    how_to_apply: str
    application_url: HttpUrl
    deadline_or_renewal: str | None = None


class Scheme(BaseModel):
    id: str
    name: str
    level: Literal["central", "state"]
    state: str | None = None
    district: str | None = None
    category: str
    source: SourceInfo
    eligibility_rules: RuleNode
    benefit: BenefitInfo
    trust: ReviewTrust


class RagChunk(BaseModel):
    id: str
    scheme_id: str
    section: str
    language: str = "en"
    citation_ref: str
    last_updated_at: date
    text: str
