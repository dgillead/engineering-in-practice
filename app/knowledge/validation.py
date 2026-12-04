from app.schemas.projects import ProjectsDocument
from app.schemas.skills import SkillsDocument
from app.schemas.experience import ExperienceDocument
from app.schemas.profile import ProfileDocument


def validate_project_skill_references(projects: ProjectsDocument, skills: SkillsDocument) -> None:
    valid_skill_ids = {skill.id for skill in skills.skills}

    for project in projects.projects:
        _validate_references("project", project.id, project.skill_ids, valid_skill_ids, "skill")


def validate_project_role_references(projects: ProjectsDocument, experience: ExperienceDocument) -> None:
    valid_role_ids = {role.id for role in experience.experience}

    for project in projects.projects:
        _validate_references("project", project.id, project.related_role_ids, valid_role_ids, "role")


def validate_skill_project_references(skills: SkillsDocument, projects: ProjectsDocument) -> None:
    valid_project_ids = {project.id for project in projects.projects}

    for skill in skills.skills:
        _validate_references("skill", skill.id, skill.related_project_ids, valid_project_ids, "project")


def validate_profile_skill_references(profile: ProfileDocument, skills: SkillsDocument) -> None:
    valid_skill_ids = {skill.id for skill in skills.skills}
    _validate_references(
        "profile",
        profile.profile.id,
        profile.profile.skill_ids,
        valid_skill_ids,
        "skill",
    )


def validate_profile_featured_project_references(
    profile: ProfileDocument, projects: ProjectsDocument
) -> None:
    valid_project_ids = {project.id for project in projects.projects}
    _validate_references(
        "profile",
        profile.profile.id,
        profile.profile.featured_project_ids,
        valid_project_ids,
        "project",
    )


def validate_experience_skill_references(
    experience: ExperienceDocument, skills: SkillsDocument
) -> None:
    valid_skill_ids = {skill.id for skill in skills.skills}

    for role in experience.experience:
        _validate_references("role", role.id, role.skill_ids, valid_skill_ids, "skill")


def validate_experience_project_references(
    experience: ExperienceDocument, projects: ProjectsDocument
) -> None:
    valid_project_ids = {project.id for project in projects.projects}

    for role in experience.experience:
        _validate_references("role", role.id, role.project_ids, valid_project_ids, "project")


def _validate_references(
    source_type: str,
    source_id: str,
    reference_ids: list[str],
    valid_ids: set[str],
    reference_type: str,
) -> None:
    for reference_id in reference_ids:
        if reference_id not in valid_ids:
            raise ValueError(
                f"{source_type} '{source_id}' references "
                f"nonexistent {reference_type} '{reference_id}'"
            )