SEARCH_SKILLS_TOOL = {
    "type": "function",
    "name": "search_skills",
    "description": (
        "Search approved professional skills using case-insensitive "
        "partial matching against skill names, keywords, and competencies. "
        "Use a concise technology or competency search term rather than "
        "a complete question."
    ),
    "strict": True,
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": (
                    "The skill name or keyword to search for, "
                    "such as 'Python' or 'GCP'."
                )
            }
        },
        "required": ["query"],
        "additionalProperties": False
    }
}

SEARCH_PROJECTS_TOOL = {
    "type": "function",
    "name": "search_projects",
    "description": (
        "Search approved professional projects using case-insensitive "
        "partial matching against project IDs, names, keywords, summaries, "
        "business problems, solutions, contributions, and outcomes. "
        "When a project ID is returned by another tool, use that ID "
        "to retrieve the referenced project."
    ),
    "strict": True,
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": (
                    "Project name or keyword to search for, "
                    "such as 'cloud migration'."
                )
            }
        },
        "required": ["query"],
        "additionalProperties": False
    }
}

SEARCH_EXPERIENCE_TOOL = {
    "type": "function",
    "name": "search_experience",
    "description": (
        "Search approved professional employment records. "
        "Use this tool for questions about the portfolio owner's "
        "career history, positions, and responsibilities. "
        "The owner's first name, last name, full name, or "
        "honorific plus last name (such as 'Mr Gillead') "
        "can retrieve all documented roles. "
        "Company names, job titles, and responsibility keywords "
        "are also supported. Use concise search terms."
    ),
    "strict": True,
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": (
                    "Company name or job title to search for, "
                    "such as 'RXO' or 'Lead Software Engineer'."
                )
            }
        },
        "required": ["query"],
        "additionalProperties": False
    }
}

GET_PROJECTS_FOR_SKILL_TOOL = {
    "type": "function",
    "name": "get_projects_for_skill",
    "description": (
        "Retrieve projects explicitly associated with a technical skill. "
        "Use search_skills first to identify the exact skill ID. "
        "Use this tool when answering which projects involved a technology "
        "or how that technology was applied in professional work. "
        "IMPORTANT: Project relationships may be stored in project.skill_ids "
        "even when the skill's related_project_ids list is empty. "
        "An empty related_project_ids list does not mean there are no "
        "associated projects. Never infer undocumented relationships."
    ),
    "strict": True,
    "parameters": {
        "type": "object",
        "properties": {
            "skill_id": {
                "type": "string",
                "description": (
                    "The exact ID from a retrieved skill record."
                )
            }
        },
        "required": ["skill_id"],
        "additionalProperties": False
    }
}

TOOLS = [
    SEARCH_SKILLS_TOOL,
    SEARCH_PROJECTS_TOOL,
    SEARCH_EXPERIENCE_TOOL,
    GET_PROJECTS_FOR_SKILL_TOOL
]