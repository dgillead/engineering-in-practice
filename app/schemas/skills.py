from pydantic import BaseModel
from typing import Literal
from pydantic import BaseModel, ConfigDict

class Skill(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    category: str
    experience_level: Literal[
        "professional",
        "hands_on",
        "learning"
    ]
    competencies: list[str]
    related_project_ids: list[str]
    keywords: list[str]
    publication_status: Literal[
        "approved",
        "pending_review"
    ]

class SkillsDocument(BaseModel):
    skills: list[Skill]