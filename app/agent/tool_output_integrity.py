import json
from app.knowledge.initialization import KnowledgeBase

class ToolOutputIntegrityError(RuntimeError):
    pass


def verify_tool_output(
    knowledge_base: KnowledgeBase,
    tool_name: str,
    output: str
) -> str:
    collections = {
        "search_skills": (
            "skills",
            knowledge_base.skills.skills
        ),
        "search_projects": (
            "projects",
            knowledge_base.projects.projects
        ),
        "search_experience": (
            "experience",
            knowledge_base.experience.experience
        ),
        "get_projects_for_skill": (
            "projects",
            knowledge_base.projects.projects
        )
    }

    if tool_name not in collections:
        raise ToolOutputIntegrityError(
            "Unknown tool output type"
        )

    result_key, approved_records = collections[tool_name]

    try:
        payload = json.loads(output)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ToolOutputIntegrityError(
            "Invalid tool output"
        ) from exc

    if (
        not isinstance(payload, dict)
        or set(payload) != {result_key}
        or not isinstance(payload[result_key], list)
    ):
        raise ToolOutputIntegrityError(
            "Unexpected tool output structure"
        )

    approved_by_id = {
        record.id: record.model_dump(mode="json")
        for record in approved_records
    }

    seen_ids = set()

    for record in payload[result_key]:
        if not isinstance(record, dict):
            raise ToolOutputIntegrityError(
                "Invalid record in tool output"
            )

        record_id = record.get("id")

        if (
            not isinstance(record_id, str)
            or record_id in seen_ids
            or approved_by_id.get(record_id) != record
        ):
            raise ToolOutputIntegrityError(
                "Tool output differs from approved knowledge"
            )

        seen_ids.add(record_id)

    return output
