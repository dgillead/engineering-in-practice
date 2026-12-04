import json
from pathlib import Path
from app.agent.executor import execute_tool_call
from app.knowledge.initialization import initialize_knowledge_base
import pytest
from pydantic import ValidationError
from unittest.mock import Mock, patch


def test_execute_search_skills_returns_matching_results():
    # Arrange
    knowledge_path = (
        Path(__file__).resolve().parents[1]
        / "knowledge"
    )

    knowledge_base = initialize_knowledge_base(knowledge_path)

    expected_skill = knowledge_base.skills.skills[0]

    arguments = json.dumps({
        "query": expected_skill.name
    })

    # Act
    result = execute_tool_call(
        knowledge_base=knowledge_base,
        tool_name="search_skills",
        arguments=arguments
    )

    # Assert
    parsed_result = json.loads(result)

    assert "skills" in parsed_result
    assert any(
        skill["id"] == expected_skill.id
        for skill in parsed_result["skills"]
    )


def test_execute_tool_call_rejects_unsupported_tool():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"
    knowledge_base = initialize_knowledge_base(knowledge_path)

    # Act & Assert
    with pytest.raises(ValueError, match="Unsupported tool"):
        execute_tool_call(
            knowledge_base=knowledge_base,
            tool_name="delete_all_records",
            arguments='{"query": "GCP"}'
        )


@pytest.mark.parametrize(
    "arguments",
    [
        '{}',
        '{"query": ""}',
        '{"query": "   "}',
        '{"query": 123}',
        '{"query": "GCP", "unexpected": true}',
        '{"query": }'
    ]
)
def test_execute_tool_call_rejects_invalid_arguments(arguments):
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"
    knowledge_base = initialize_knowledge_base(knowledge_path)

    # Act & Assert
    with pytest.raises(ValidationError):
        execute_tool_call(
            knowledge_base=knowledge_base,
            tool_name="search_skills",
            arguments=arguments
        )


def test_execute_search_projects_returns_matching_results():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"
    knowledge_base = initialize_knowledge_base(knowledge_path)

    expected_project = knowledge_base.projects.projects[0]

    arguments = json.dumps({
        "query": expected_project.name
    })

    # Act
    result = execute_tool_call(
        knowledge_base=knowledge_base,
        tool_name="search_projects",
        arguments=arguments
    )

    # Assert
    parsed_result = json.loads(result)

    assert "projects" in parsed_result
    assert any(
        project["id"] == expected_project.id
        for project in parsed_result["projects"]
    )


def test_execute_search_experience_returns_matching_roles():
    # Arrange
    knowledge_path = (
        Path(__file__).resolve().parents[1] / "knowledge"
    )

    knowledge_base = initialize_knowledge_base(knowledge_path)

    expected_experience = knowledge_base.experience.experience[0]
    company = expected_experience.company

    expected_ids = {
        role.id
        for role in knowledge_base.experience.experience
        if role.company.casefold() == company.casefold()
    }

    arguments = json.dumps({
        "query": company
    })

    # Act
    result = execute_tool_call(
        knowledge_base=knowledge_base,
        tool_name="search_experience",
        arguments=arguments
    )

    # Assert
    parsed_result = json.loads(result)

    assert "experience" in parsed_result

    actual_ids = {
        role["id"]
        for role in parsed_result["experience"]
    }

    assert actual_ids == expected_ids

def test_get_projects_for_skill_tool():
    # Arrange
    knowledge_base = Mock()

    project = Mock()
    project.model_dump.return_value = {
        "id": "freight-pricing-platform",
        "name": "Enterprise Freight Pricing Platform"
    }

    # Act
    with patch(
        "app.agent.executor.get_projects_for_skill",
        return_value=[project]
    ) as mock_retrieval:

        result = execute_tool_call(
            knowledge_base=knowledge_base,
            tool_name="get_projects_for_skill",
            arguments='{"skill_id": "azure"}'
        )

    # Assert
    parsed_result = json.loads(result)

    assert parsed_result["projects"] == [
        {
            "id": "freight-pricing-platform",
            "name": "Enterprise Freight Pricing Platform"
        }
    ]

    mock_retrieval.assert_called_once_with(
        knowledge_base,
        "azure"
    )


@pytest.mark.parametrize(
    "arguments",
    [
        '{"skill_id": "   "}',
        '{"skill_id": 123}',
        '{"skill_id": "azure", "unexpected": true}'
    ]
)
def test_get_projects_for_skill_rejects_invalid_arguments(
    arguments
):
    with pytest.raises(ValidationError):
        execute_tool_call(
            knowledge_base=Mock(),
            tool_name="get_projects_for_skill",
            arguments=arguments
        )