from app.agent.tools import SEARCH_SKILLS_TOOL
from app.agent.tools import SEARCH_PROJECTS_TOOL, TOOLS
from app.agent.tools import SEARCH_EXPERIENCE_TOOL
from app.agent.tools import GET_PROJECTS_FOR_SKILL_TOOL

def test_search_skills_tool_schema():
    # Arrange
    tool = SEARCH_SKILLS_TOOL

    # Assert
    assert tool["type"] == "function"
    assert tool["name"] == "search_skills"
    assert tool["strict"] is True

    parameters = tool["parameters"]

    assert parameters["type"] == "object"
    assert parameters["required"] == ["query"]
    assert parameters["additionalProperties"] is False
    assert parameters["properties"]["query"]["type"] == "string"

def test_search_projects_tool_schema():
    tool = SEARCH_PROJECTS_TOOL

    assert tool["type"] == "function"
    assert tool["name"] == "search_projects"
    assert tool["strict"] is True

    parameters = tool["parameters"]

    assert parameters["type"] == "object"
    assert parameters["required"] == ["query"]
    assert parameters["additionalProperties"] is False
    assert parameters["properties"]["query"]["type"] == "string"


def test_tools_contains_search_functions():
    tool_names = {tool["name"] for tool in TOOLS}

    assert tool_names == {
        "search_skills",
        "search_projects",
        "search_experience",
        "get_projects_for_skill"
    }


def test_search_experience_tool_schema():
    tool = SEARCH_EXPERIENCE_TOOL

    assert tool["type"] == "function"
    assert tool["name"] == "search_experience"
    assert tool["strict"] is True

    parameters = tool["parameters"]

    assert parameters["required"] == ["query"]
    assert parameters["additionalProperties"] is False
    assert parameters["properties"]["query"]["type"] == "string"

def test_get_projects_for_skill_tool_is_registered():
    assert GET_PROJECTS_FOR_SKILL_TOOL in TOOLS

    assert (
        GET_PROJECTS_FOR_SKILL_TOOL["name"]
        == "get_projects_for_skill"
    )

    parameters = GET_PROJECTS_FOR_SKILL_TOOL["parameters"]

    assert parameters["required"] == ["skill_id"]
    assert parameters["additionalProperties"] is False