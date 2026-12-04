from pathlib import Path
from app.schemas.skills import SkillsDocument
from app.knowledge.loader import load_skills
import pytest
from pydantic import ValidationError
import json
from app.schemas.profile import ProfileDocument
from app.knowledge import loader
from app.schemas.experience import ExperienceDocument
from app.schemas.projects import ProjectsDocument

def test_load_skills_returns_validated_document():
    # Arrange
    file_path = Path(__file__).resolve().parents[1] / "knowledge" / "skills.json"

    # Act
    result = load_skills(file_path)

    # Assert
    assert isinstance(result, SkillsDocument)
    assert len(result.skills) > 0

def test_load_skills_rejects_invalid_data(tmp_path):
    # Arrange
    file_path = tmp_path / "skills.json"
    file_path.write_text('{"skills": [{"id": "invalid-skill"}]}', encoding="utf-8")

    # Act & Assert
    with pytest.raises(ValidationError):
        load_skills(file_path)

def test_load_skills_rejects_unapproved_records(tmp_path):
    # Arrange
    source_path = (
        Path(__file__).resolve().parents[1]
        / "knowledge"
        / "skills.json"
    )

    data = json.loads(
        source_path.read_text(encoding="utf-8")
    )

    data["skills"][0]["publication_status"] = "pending_review"
    test_file = tmp_path / "skills.json"
    test_file.write_text(json.dumps(data), encoding="utf-8")

    # Act & Assert
    with pytest.raises(ValueError, match="not approved"):
        load_skills(test_file)

def test_load_profile_returns_validated_document():
    # Arrange
    file_path = Path(__file__).resolve().parents[1] / "knowledge" / "profile.json"

    # Act
    result = loader.load_profile(file_path)

    # Assert
    assert isinstance(result, ProfileDocument)
    assert result.profile.publication_status == "approved"

def test_load_profile_rejects_unapproved_profile(tmp_path):
    # Arrange
    source_path = (
        Path(__file__).resolve().parents[1]
        / "knowledge"
        / "profile.json"
    )

    data = json.loads(
        source_path.read_text(encoding="utf-8")
    )

    data["profile"]["publication_status"] = "pending_review"

    test_file = tmp_path / "profile.json"
    test_file.write_text(json.dumps(data), encoding="utf-8")

    # Act & Assert
    with pytest.raises(ValueError, match="not approved for publication"):
        loader.load_profile(test_file)

def test_load_experience_returns_validated_document():
    # Arrange
    file_path = Path(__file__).resolve().parents[1] / "knowledge" / "experience.json"

    # Act
    result = loader.load_experience(file_path)

    # Assert
    assert isinstance(result, ExperienceDocument)
    assert len(result.experience) == 6
    assert all(role.publication_status == "approved" for role in result.experience)

def test_load_experience_rejects_unapproved_records(tmp_path):
    # Arrange
    source_path = (
        Path(__file__).resolve().parents[1]
        / "knowledge"
        / "experience.json"
    )

    data = json.loads(
        source_path.read_text(encoding="utf-8")
    )

    data["experience"][0]["publication_status"] = "pending_review"

    test_file = tmp_path / "experience.json"
    test_file.write_text(json.dumps(data), encoding="utf-8")

    # Act & Assert
    with pytest.raises(ValueError, match="not approved for publication"):
        loader.load_experience(test_file)

def test_load_projects_returns_validated_document():
    # Arrange
    file_path = Path(__file__).resolve().parents[1] / "knowledge" / "projects.json"

    # Act
    result = loader.load_projects(file_path)

    # Assert
    assert isinstance(result, ProjectsDocument)
    assert len(result.projects) == 4
    assert all(project.publication_status == "approved" for project in result.projects)

def test_load_projects_rejects_unapproved_records(tmp_path):
    # Arrange
    source_path = (
        Path(__file__).resolve().parents[1]
        / "knowledge"
        / "projects.json"
    )

    data = json.loads(
        source_path.read_text(encoding="utf-8")
    )

    data["projects"][0]["publication_status"] = "pending_review"

    test_file = tmp_path / "projects.json"
    test_file.write_text(json.dumps(data), encoding="utf-8")

    # Act & Assert
    with pytest.raises(ValueError, match="not approved"):
        loader.load_projects(test_file)