import json
from pydantic import BaseModel, ConfigDict, field_validator
from app.knowledge.initialization import KnowledgeBase
from app.knowledge.retrieval import search_skills, search_projects, search_experience, get_projects_for_skill

class SearchArguments(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    query: str

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:
        normalized = value.strip()

        if not normalized:
            raise ValueError("Search query cannot be empty")

        return normalized

class SkillIdArguments(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    skill_id: str

    @field_validator("skill_id")
    @classmethod
    def validate_skill_id(cls, value: str) -> str:
        normalized = value.strip()

        if not normalized:
            raise ValueError("Skill ID cannot be blank")

        return normalized

def execute_tool_call(
    knowledge_base: KnowledgeBase,
    tool_name: str,
    arguments: str
) -> str:
    if tool_name not in {"search_skills", "search_projects", "search_experience", "get_projects_for_skill"}:
        raise ValueError(f"Unsupported tool: {tool_name}")

    if tool_name == "get_projects_for_skill":
        parsed_arguments = SkillIdArguments.model_validate_json(
            arguments
        )

        projects = get_projects_for_skill(
            knowledge_base,
            parsed_arguments.skill_id
        )

        return json.dumps({
            "projects": [
                project.model_dump(mode="json")
                for project in projects
            ]
        })

    validated_arguments = SearchArguments.model_validate_json(
        arguments
    )

    if tool_name == "search_skills":
        results = search_skills(
            knowledge_base,
            validated_arguments.query
        )

        return json.dumps({
            "skills": [
                skill.model_dump(mode="json")
                for skill in results
            ]
        })

    if tool_name == "search_projects":
        results = search_projects(
            knowledge_base,
            validated_arguments.query
        )

        return json.dumps({
            "projects": [
                project.model_dump(mode="json")
                for project in results
            ]
        })

    if tool_name == "search_experience":
        results = search_experience(
            knowledge_base,
            validated_arguments.query
        )

        return json.dumps({
            "experience": [
                experience.model_dump(mode="json")
                for experience in results
            ]
        })

    raise RuntimeError("Unexpected tool execution state")