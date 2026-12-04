from app.knowledge.initialization import KnowledgeBase
from app.schemas.skills import Skill
from app.schemas.projects import Project
from app.schemas.experience import Experience
from collections.abc import Callable, Iterable
from typing import TypeVar

TRecord = TypeVar("Trecord")

def _search_exact(records: Iterable[TRecord], query: str, fields: Callable[[TRecord], Iterable[str]]) -> list[TRecord]:
    normalized_query = query.strip().casefold()

    if not normalized_query:
        return []

    return [
        record
        for record in records
        if any(
            normalized_query == value.strip().casefold()
            for value in fields(record)
        )
    ]

def _search_contains(
    records: Iterable[TRecord],
    query: str,
    fields: Callable[[TRecord], Iterable[str]]
) -> list[TRecord]:

    normalized_query = query.strip().casefold()

    if not normalized_query:
        return []

    return [
        record
        for record in records
        if any(
            normalized_query in value.casefold()
            for value in fields(record)
            if isinstance(value, str)
        )
    ]

def get_skill_by_id(knowledge_base: KnowledgeBase, skill_id: str) -> Skill | None:
    return next((skill for skill in knowledge_base.skills.skills if skill.id == skill_id), None)

def search_skills(knowledge_base: KnowledgeBase, query: str) -> list[Skill]:
    return _search_contains(
        knowledge_base.skills.skills,
        query,
        lambda skill: [
            skill.name,
            *skill.keywords,
            *skill.competencies
        ]
    )

def get_project_by_id(knowledge_base: KnowledgeBase, project_id: str) -> Project | None:
    return next(
        (project for project in knowledge_base.projects.projects if project.id == project_id),
        None
    )

def search_projects(
    knowledge_base: KnowledgeBase,
    query: str
) -> list[Project]:
    return _search_contains(
        knowledge_base.projects.projects,
        query,
        lambda project: [
            project.id,
            project.name,
            *project.keywords,
            project.summary,
            project.business_problem,
            project.solution,
            *[
                contribution.description
                for contribution in project.contributions
            ],
            *[
                outcome.description
                for outcome in project.outcomes
            ]
        ]
    )

def get_experience_by_id(knowledge_base: KnowledgeBase, experience_id: str) -> Experience | None:
    return next(
        (experience for experience in knowledge_base.experience.experience if experience.id == experience_id),
        None
    )

def search_experience(
    knowledge_base: KnowledgeBase,
    query: str
) -> list[Experience]:
    normalized_query = " ".join(query.strip().casefold().split())

    if not normalized_query:
        return []

    profile_document = getattr(knowledge_base, "profile", None)
    profile = getattr(profile_document, "profile", None)
    full_name = getattr(profile, "full_name", None)

    if isinstance(full_name, str):
        name_parts = full_name.strip().casefold().split()

        if len(name_parts) >= 2:
            first_name = name_parts[0]
            last_name = name_parts[-1]

            owner_aliases = {
                first_name,
                last_name,
                " ".join(name_parts),
                f"mr {last_name}",
                f"mr. {last_name}"
            }

            if normalized_query in owner_aliases:
                return list(knowledge_base.experience.experience)

    # Otherwise, use normal field-based searching.
    return _search_contains(
        knowledge_base.experience.experience,
        query,
        lambda experience: [
            experience.company,
            experience.title,
            experience.summary,
            *[
                responsibility.description
                for responsibility in experience.responsibilities
            ],
            *[
                achievement.description
                for achievement in experience.achievements
            ]
        ]
    )

def get_projects_for_skill(
    knowledge_base: KnowledgeBase,
    skill_id: str
) -> list[Project]:

    skill = get_skill_by_id(
        knowledge_base,
        skill_id
    )

    if skill is None:
        return []

    related_project_ids = set(
        skill.related_project_ids
    )

    return [
        project
        for project in knowledge_base.projects.projects
        if (
            skill.id in project.skill_ids
            or project.id in related_project_ids
        )
    ]