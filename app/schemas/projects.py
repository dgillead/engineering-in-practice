from pydantic import BaseModel, ConfigDict
from typing import Literal

class EvidenceItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    description: str

class Project(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    category: str
    status: Literal["production", "in_progress"]
    publication_status: Literal["approved", "pending_review"]
    summary: str
    business_problem: str
    solution: str
    contributions: list[EvidenceItem]
    outcomes: list[EvidenceItem]
    skill_ids: list[str]
    keywords: list[str]
    related_role_ids: list[str]
    scope: str | None = None

class ProjectsDocument(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: str
    description: str
    projects: list[Project]