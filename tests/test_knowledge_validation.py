from pathlib import Path
import pytest
from app.knowledge import loader
from app.knowledge.validation import validate_project_skill_references
from app.knowledge.validation import validate_project_role_references
from app.knowledge.validation import validate_skill_project_references
from app.knowledge.validation import validate_profile_skill_references
from app.knowledge.validation import validate_profile_featured_project_references
from app.knowledge.validation import validate_experience_skill_references
from app.knowledge.validation import validate_experience_project_references


def test_rejects_project_with_invalid_skill_reference():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    projects = loader.load_projects(knowledge_path / "projects.json")
    skills = loader.load_skills(knowledge_path / "skills.json")

    projects.projects[0].skill_ids.append("nonexistent-skill")

    # Act & Assert
    with pytest.raises(ValueError, match="nonexistent-skill"):
        validate_project_skill_references(projects, skills)


def test_accepts_valid_project_skill_references():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    projects = loader.load_projects(knowledge_path / "projects.json")
    skills = loader.load_skills(knowledge_path / "skills.json")

    # Act
    result = validate_project_skill_references(projects, skills)

    # Assert
    assert result is None


def test_rejects_project_with_invalid_role_reference():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    projects = loader.load_projects(knowledge_path / "projects.json")
    experience = loader.load_experience(knowledge_path / "experience.json")

    projects.projects[0].related_role_ids.append("nonexistent-role")

    # Act & Assert
    with pytest.raises(ValueError, match="nonexistent-role"):
        validate_project_role_references(projects, experience)


def test_accepts_valid_project_role_references():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    projects = loader.load_projects(knowledge_path / "projects.json")
    experience = loader.load_experience(knowledge_path / "experience.json")

    assert any(project.related_role_ids for project in projects.projects)

    # Act
    result = validate_project_role_references(projects, experience)

    # Assert
    assert result is None


def test_rejects_skill_with_invalid_project_reference():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    skills = loader.load_skills(knowledge_path / "skills.json")
    projects = loader.load_projects(knowledge_path / "projects.json")

    skills.skills[0].related_project_ids.append("nonexistent-project")

    # Act & Assert
    with pytest.raises(ValueError, match="nonexistent-project"):
        validate_skill_project_references(skills, projects)


def test_accepts_valid_skill_project_references():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    skills = loader.load_skills(knowledge_path / "skills.json")
    projects = loader.load_projects(knowledge_path / "projects.json")

    assert any(skill.related_project_ids for skill in skills.skills)

    # Act
    result = validate_skill_project_references(skills, projects)

    # Assert
    assert result is None


def test_rejects_profile_with_invalid_skill_reference():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    profile = loader.load_profile(knowledge_path / "profile.json")
    skills = loader.load_skills(knowledge_path / "skills.json")

    profile.profile.skill_ids.append("nonexistent-skill")

    # Act & Assert
    with pytest.raises(ValueError, match="nonexistent-skill"):
        validate_profile_skill_references(profile, skills)


def test_accepts_valid_profile_skill_references():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    profile = loader.load_profile(knowledge_path / "profile.json")
    skills = loader.load_skills(knowledge_path / "skills.json")

    assert profile.profile.skill_ids

    # Act
    result = validate_profile_skill_references(profile, skills)

    # Assert
    assert result is None


def test_rejects_profile_with_invalid_featured_project_reference():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    profile = loader.load_profile(knowledge_path / "profile.json")
    projects = loader.load_projects(knowledge_path / "projects.json")

    profile.profile.featured_project_ids.append("nonexistent-project")

    # Act & Assert
    with pytest.raises(ValueError, match="nonexistent-project"):
        validate_profile_featured_project_references(profile, projects)


def test_accepts_valid_profile_featured_project_references():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    profile = loader.load_profile(knowledge_path / "profile.json")
    projects = loader.load_projects(knowledge_path / "projects.json")

    assert profile.profile.featured_project_ids

    # Act
    result = validate_profile_featured_project_references(profile, projects)

    # Assert
    assert result is None


def test_rejects_experience_with_invalid_skill_reference():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    experience = loader.load_experience(knowledge_path / "experience.json")
    skills = loader.load_skills(knowledge_path / "skills.json")

    role = next(r for r in experience.experience if r.skill_ids)
    role.skill_ids.append("nonexistent-skill")

    # Act & Assert
    with pytest.raises(ValueError, match="nonexistent-skill"):
        validate_experience_skill_references(experience, skills)


def test_accepts_valid_experience_skill_references():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    experience = loader.load_experience(knowledge_path / "experience.json")
    skills = loader.load_skills(knowledge_path / "skills.json")

    assert any(role.skill_ids for role in experience.experience)

    # Act
    result = validate_experience_skill_references(experience, skills)

    # Assert
    assert result is None


def test_rejects_experience_with_invalid_project_reference():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    experience = loader.load_experience(knowledge_path / "experience.json")
    projects = loader.load_projects(knowledge_path / "projects.json")

    role = next(r for r in experience.experience if r.project_ids)
    role.project_ids.append("nonexistent-project")

    # Act & Assert
    with pytest.raises(ValueError, match="nonexistent-project"):
        validate_experience_project_references(experience, projects)


def test_accepts_valid_experience_project_references():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    experience = loader.load_experience(knowledge_path / "experience.json")
    projects = loader.load_projects(knowledge_path / "projects.json")

    assert any(role.project_ids for role in experience.experience)

    # Act
    result = validate_experience_project_references(experience, projects)

    # Assert
    assert result is None