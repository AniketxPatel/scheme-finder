from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class UserProfile(BaseModel):
    state: str | None = None
    district: str | None = None
    age: int | None = Field(default=None, ge=0, le=120)
    gender: Literal["male", "female", "other"] | None = None
    annual_income: int | None = Field(default=None, ge=0)
    occupation: str | None = None
    category: Literal["general", "obc", "sc", "st", "ews"] | None = None
    family_size: int | None = Field(default=None, ge=1)
    is_student: bool | None = None
    has_disability: bool | None = None
    is_farmer: bool | None = None
    extra: dict[str, object] = Field(default_factory=dict)
