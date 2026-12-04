from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

class Education(BaseModel):
    model_config = ConfigDict(extra="forbid")

    credential: str
    field_of_study: str

class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    publication_status: Literal[
        "approved",
        "pending_review"
    ]
    current_title: str
    professional_summary: str
    education: list[Education]
    professional_focus: list[str]
    current_learning_focus: list[str]
    skill_ids: list[str]
    featured_project_ids: list[str]
    full_name: str = Field(min_length=1)

class ProfileDocument(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: str
    profile: Profile