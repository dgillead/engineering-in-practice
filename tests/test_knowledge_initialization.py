from pathlib import Path
from app.knowledge.initialization import initialize_knowledge_base
from app.schemas.profile import ProfileDocument
from app.schemas.experience import ExperienceDocument
from app.schemas.skills import SkillsDocument
from app.schemas.projects import ProjectsDocument
import json
import shutil
import pytest

def test_initialize_returns_validated_knowledge_base():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    # Act
    knowledge_base = initialize_knowledge_base(knowledge_path)

    # Assert
    assert isinstance(knowledge_base.profile, ProfileDocument)
    assert isinstance(knowledge_base.experience, ExperienceDocument)
    assert isinstance(knowledge_base.skills, SkillsDocument)
    assert isinstance(knowledge_base.projects, ProjectsDocument)

def test_initalization_rejects_invalid_skill_reference(tmp_path):
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    # Copy approved knowledge files to temporary directory
    for filname in ["profile.json", "experience.json", "skills.json", "projects.json"]:
        shutil.copy(knowledge_path / filname, tmp_path / filname)

    # Introduce an invalid project-to-skill reference
    projects_path = tmp_path / "projects.json"
    projects_data = json.loads(projects_path.read_text(encoding="utf-8"))
    projects_data["projects"][0]["skill_ids"].append("nonexistent-skill")
    projects_path.write_text(json.dumps(projects_data, indent=2), encoding="utf-8")

    # Act & Assert
    with pytest.raises(ValueError, match="nonexistent-skill"):
        initialize_knowledge_base(tmp_path)