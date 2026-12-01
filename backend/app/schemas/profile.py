from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserProfile(BaseModel):
    """Single source of truth for user eligibility; rejects unknown PII fields."""

    model_config = ConfigDict(extra="forbid")

    state: str = Field(min_length=2, max_length=64)
    district: str | None = Field(default=None, min_length=2, max_length=64)
    age: int = Field(ge=0, le=120)
    gender: Literal["male", "female", "other"]
    annual_income: int = Field(ge=0, le=1_000_000_000)
    occupation: str = Field(min_length=2, max_length=64)
    category: Literal["general", "obc", "sc", "st", "ews"]
    family_size: int = Field(ge=1, le=50)
    is_student: bool
    is_farmer: bool
    has_disability: bool
    marital_status: Literal["single", "married", "widowed", "divorced"] | None = None
    extra: dict[str, str | int | float | bool] = Field(default_factory=dict)

    @field_validator("state", "district", "occupation", "gender", "category", "marital_status", mode="before")
    @classmethod
    def _clean_text(cls, val: Any) -> Any:
        if isinstance(val, str):
            cleaned = val.strip().lower()
            return cleaned or None
        return val
