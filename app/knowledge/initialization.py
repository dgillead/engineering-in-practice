from pathlib import Path
from dataclasses import dataclass
from app.schemas.profile import ProfileDocument
from app.schemas.experience import ExperienceDocument
from app.schemas.skills import SkillsDocument
from app.schemas.projects import ProjectsDocument
from app.knowledge import loader
from app.knowledge.validation import (
    validate_experience_project_references,
    validate_experience_skill_references,
    validate_profile_featured_project_references,
    validate_profile_skill_references,
    validate_project_role_references,
    validate_project_skill_references,
    validate_skill_project_references,
)


@dataclass(frozen=True)
class KnowledgeBase:
    profile: ProfileDocument
    experience: ExperienceDocument
    skills: SkillsDocument
    projects: ProjectsDocument

def initialize_knowledge_base(knowledge_path: Path) -> KnowledgeBase:
    # Load each document
    profile = loader.load_profile(knowledge_path / "profile.json")
    experience = loader.load_experience(knowledge_path / "experience.json")
    skills = loader.load_skills(knowledge_path / "skills.json")
    projects = loader.load_projects(knowledge_path / "projects.json")

    # Validate relationships across documents
    validate_project_skill_references(projects, skills)
    validate_project_role_references(projects, experience)
    validate_skill_project_references(skills, projects)
    validate_profile_skill_references(profile, skills)
    validate_profile_featured_project_references(profile, projects)
    validate_experience_skill_references(experience, skills)
    validate_experience_project_references(experience, projects)

    return KnowledgeBase(profile, experience, skills, projects)