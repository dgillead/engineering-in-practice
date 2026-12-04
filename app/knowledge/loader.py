from pathlib import Path
from app.schemas.skills import SkillsDocument
from app.schemas.profile import ProfileDocument
from app.schemas.experience import ExperienceDocument
from app.schemas.projects import ProjectsDocument
from typing import TypeVar
from pydantic import BaseModel

TDocument = TypeVar("TDocument", bound=BaseModel)

def _load_document(file_path: Path, document_type: type[TDocument]) -> TDocument:
    json_content = file_path.read_text(encoding="utf-8")
    return document_type.model_validate_json(json_content)

def load_skills(file_path: Path) -> SkillsDocument:
    document = _load_document(file_path, SkillsDocument)

    for skill in document.skills:
        if skill.publication_status != "approved":
            raise ValueError(f"Skill {skill.id} is not approved for publication")

    return document

def load_profile(file_path: Path) -> ProfileDocument:
    document = _load_document(file_path, ProfileDocument)

    if document.profile.publication_status != "approved":
        raise ValueError(f"Profile {document.profile.id} is not approved for publication")

    return document

def load_experience(file_path: Path) -> ExperienceDocument:
    document = _load_document(file_path, ExperienceDocument)

    for role in document.experience:
        if role.publication_status != "approved":
            raise ValueError(f"Experience {role.id} is not approved for publication")

    return document

def load_projects(file_path: Path) -> ProjectsDocument:
    document = _load_document(file_path, ProjectsDocument)

    for project in document.projects:
        if project.publication_status != "approved":
            raise ValueError(f"Project {project.id} is not approved for publication")

    return document