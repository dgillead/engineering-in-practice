from pydantic import BaseModel, ConfigDict
from typing import Literal
import re
from datetime import date
from pydantic import field_validator
from typing import Self
from pydantic import model_validator

class Responsibility(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    description: str

class Achievement(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    description: str

class Experience(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    company: str
    title: str
    start_date: str
    end_date: str | None
    is_current_role: bool
    date_review_status: str
    summary: str
    responsibilities: list[Responsibility]
    achievements: list[Achievement]
    skill_ids: list[str]
    project_ids: list[str]
    publication_status: Literal[
        "approved",
        "pending_review"
    ]

    @field_validator("start_date", "end_date")
    @classmethod
    def validate_date_format(cls, value: str| None) -> str | None:
        if value is None:
            return value

        if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", value):
            raise ValueError("Date must be in YYYY-MM format")

        date.fromisoformat(f"{value}-01")

        return value

    @model_validator(mode="after")
    def validate_role_dates(self) -> Self:
        if self.is_current_role and self.end_date is not None:
            raise ValueError("Current roles cannot have an end date")

        if not self.is_current_role and self.end_date is None:
            raise ValueError("Previous roles must have an end date")

        return self

class ExperienceDocument(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: str
    description: str
    experience: list[Experience]