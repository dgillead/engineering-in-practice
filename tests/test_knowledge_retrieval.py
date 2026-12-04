from pathlib import Path
from app.knowledge.initialization import initialize_knowledge_base
from app.knowledge.retrieval import get_skill_by_id
from app.knowledge.retrieval import search_skills
from app.knowledge.retrieval import get_project_by_id
from app.knowledge.retrieval import search_projects
from app.knowledge.retrieval import get_experience_by_id
from app.knowledge.retrieval import search_experience
from types import SimpleNamespace
from app.knowledge.retrieval import _search_contains
from app.knowledge.retrieval import search_projects
from app.knowledge.retrieval import search_experience
from app.knowledge.retrieval import get_projects_for_skill

def test_get_skill_vby_id_returns_matching_skill():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"
    knowledge_base = initialize_knowledge_base(knowledge_path)
    expected_skill = knowledge_base.skills.skills[0]

    # Act
    result = get_skill_by_id(knowledge_base, expected_skill.id)

    # Assert
    assert result is not None
    assert result == expected_skill

def test_get_skill_by_id_returns_none_when_not_found():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    knowledge_base = initialize_knowledge_base(knowledge_path)

    # Act
    result = get_skill_by_id(knowledge_base, "nonexistent-skill")

    # Assert
    assert result is None

def test_search_skills_matches_name_case_insensitively():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    knowledge_base = initialize_knowledge_base(knowledge_path)
    expected_skill = knowledge_base.skills.skills[0]

    # Act
    result = search_skills(knowledge_base, expected_skill.name.upper())

    # Assert
    assert expected_skill in result

def test_search_skills_matches_keyword():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"

    knowledge_base = initialize_knowledge_base(knowledge_path)

    expected_skill = next(skill for skill in knowledge_base.skills.skills if skill.keywords)
    keyword = expected_skill.keywords[0]

    # Act
    result = search_skills(knowledge_base, keyword)

    # Assert
    assert expected_skill in result


def test_search_skills_ignores_surrounding_whitespace():
    # Arrange
    knowledge_path = (
        Path(__file__).resolve().parents[1]
        / "knowledge"
    )

    knowledge_base = initialize_knowledge_base(knowledge_path)
    expected_skill = knowledge_base.skills.skills[0]

    # Act
    results = search_skills(
        knowledge_base,
        f"  {expected_skill.name}  "
    )

    # Assert
    assert expected_skill in results



def test_search_skills_returns_empty_list_when_no_match():
    # Arrange
    knowledge_path = (
        Path(__file__).resolve().parents[1]
        / "knowledge"
    )

    knowledge_base = initialize_knowledge_base(knowledge_path)

    # Act
    results = search_skills(
        knowledge_base,
        "nonexistent-technology-xyz"
    )

    # Assert
    assert results == []



import pytest


@pytest.mark.parametrize(
    "query",
    ["", " ", "   "]
)
def test_search_skills_returns_empty_list_for_blank_queries(query):
    # Arrange
    knowledge_path = (
        Path(__file__).resolve().parents[1]
        / "knowledge"
    )

    knowledge_base = initialize_knowledge_base(knowledge_path)

    # Act
    results = search_skills(
        knowledge_base,
        query
    )

    # Assert
    assert results == []


def test_get_project_by_id_returns_matching_project():
    # Arrange
    knowledge_path = (
        Path(__file__).resolve().parents[1]
        / "knowledge"
    )

    knowledge_base = initialize_knowledge_base(
        knowledge_path
    )

    expected_project = knowledge_base.projects.projects[0]

    # Act
    result = get_project_by_id(
        knowledge_base,
        expected_project.id
    )

    # Assert
    assert result is not None
    assert result == expected_project


def test_get_project_by_id_returns_none_when_not_found():
    # Arrange
    knowledge_path = (
        Path(__file__).resolve().parents[1]
        / "knowledge"
    )

    knowledge_base = initialize_knowledge_base(
        knowledge_path
    )

    # Act
    result = get_project_by_id(
        knowledge_base,
        "nonexistent-project"
    )

    # Assert
    assert result is None


def test_search_projects_matches_name_case_insensitively():
    # Arrange
    knowledge_path = (
        Path(__file__).resolve().parents[1]
        / "knowledge"
    )

    knowledge_base = initialize_knowledge_base(
        knowledge_path
    )

    expected_project = knowledge_base.projects.projects[0]

    # Act
    results = search_projects(
        knowledge_base,
        expected_project.name.upper()
    )

    # Assert
    assert expected_project in results


def test_search_projects_matches_keyword():
    # Arrange
    knowledge_path = (
        Path(__file__).resolve().parents[1]
        / "knowledge"
    )

    knowledge_base = initialize_knowledge_base(
        knowledge_path
    )

    expected_project = next(
        project
        for project in knowledge_base.projects.projects
        if project.keywords
    )

    keyword = expected_project.keywords[0]

    # Act
    results = search_projects(
        knowledge_base,
        keyword
    )

    # Assert
    assert expected_project in results


def test_search_projects_ignores_surrounding_whitespace():
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"
    knowledge_base = initialize_knowledge_base(knowledge_path)

    expected_project = knowledge_base.projects.projects[0]

    results = search_projects(
        knowledge_base,
        f"  {expected_project.name}  "
    )

    assert expected_project in results


def test_search_projects_returns_empty_list_when_no_match():
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"
    knowledge_base = initialize_knowledge_base(knowledge_path)

    results = search_projects(
        knowledge_base,
        "nonexistent-project-xyz"
    )

    assert results == []


@pytest.mark.parametrize("query", ["", " ", "   "])
def test_search_projects_returns_empty_list_for_blank_queries(query):
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"
    knowledge_base = initialize_knowledge_base(knowledge_path)

    results = search_projects(knowledge_base, query)

    assert results == []



def test_get_experience_by_id_returns_matching_experience():
    # Arrange
    knowledge_path = (
        Path(__file__).resolve().parents[1]
        / "knowledge"
    )

    knowledge_base = initialize_knowledge_base(
        knowledge_path
    )

    expected_experience = knowledge_base.experience.experience[0]

    # Act
    result = get_experience_by_id(
        knowledge_base,
        expected_experience.id
    )

    # Assert
    assert result is not None
    assert result == expected_experience


def test_get_experience_by_id_returns_none_when_not_found():
    # Arrange
    knowledge_path = (
        Path(__file__).resolve().parents[1]
        / "knowledge"
    )

    knowledge_base = initialize_knowledge_base(
        knowledge_path
    )

    # Act
    result = get_experience_by_id(
        knowledge_base,
        "nonexistent-experience"
    )

    # Assert
    assert result is None


def test_search_experience_matches_company():
    # Arrange
    knowledge_path = (
        Path(__file__).resolve().parents[1]
        / "knowledge"
    )

    knowledge_base = initialize_knowledge_base(
        knowledge_path
    )

    expected_experience = knowledge_base.experience.experience[0]
    company = expected_experience.company

    expected_roles = [
        experience
        for experience in knowledge_base.experience.experience
        if experience.company.casefold() == company.casefold()
    ]

    # Act
    results = search_experience(
        knowledge_base,
        company.upper()
    )

    # Assert
    assert results == expected_roles


def test_search_experience_matches_title():
    # Arrange
    knowledge_path = (
        Path(__file__).resolve().parents[1]
        / "knowledge"
    )

    knowledge_base = initialize_knowledge_base(knowledge_path)

    expected_experience = knowledge_base.experience.experience[0]

    # Act
    results = search_experience(
        knowledge_base,
        expected_experience.title.upper()
    )

    # Assert
    assert expected_experience in results


def test_search_experience_ignores_surrounding_whitespace():
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"
    knowledge_base = initialize_knowledge_base(knowledge_path)

    expected_experience = knowledge_base.experience.experience[0]

    results = search_experience(
        knowledge_base,
        f"  {expected_experience.company}  "
    )

    assert expected_experience in results


def test_search_experience_returns_empty_list_when_no_match():
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"
    knowledge_base = initialize_knowledge_base(knowledge_path)

    results = search_experience(
        knowledge_base,
        "nonexistent-company-xyz"
    )

    assert results == []


@pytest.mark.parametrize("query", ["", " ", "   "])
def test_search_experience_returns_empty_list_for_blank_queries(query):
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"
    knowledge_base = initialize_knowledge_base(knowledge_path)

    results = search_experience(knowledge_base, query)

    assert results == []

def test_search_contains_matches_part_of_competency():
    skill = SimpleNamespace(
        name="Google Cloud",
        competencies=[
            "Cloud migration and architectural evaluation",
            "Cloud application modernization"
        ]
    )

    result = _search_contains(
        [skill],
        "cloud migration",
        fields=lambda item: [
            item.name,
            *item.competencies
        ]
    )

    assert result == [skill]


def test_search_contains_is_case_insensitive():
    skill = SimpleNamespace(
        name="Google Cloud",
        competencies=["Cloud application modernization"]
    )

    result = _search_contains(
        [skill],
        "APPLICATION MODERNIZATION",
        fields=lambda item: [
            item.name,
            *item.competencies
        ]
    )

    assert result == [skill]


def test_search_contains_rejects_blank_queries():
    skill = SimpleNamespace(
        name="Google Cloud",
        competencies=["Cloud migration"]
    )

    result = _search_contains(
        [skill],
        "   ",
        fields=lambda item: [
            item.name,
            *item.competencies
        ]
    )

    assert result == []

def test_search_projects_matches_contribution_description():
    # Arrange
    project = SimpleNamespace(
        id="freight-pricing-platform",
        name="Enterprise Freight Pricing Platform",
        keywords=["freight pricing", "pricing platform"],
        summary="Modern enterprise pricing application.",
        business_problem="Legacy application modernization.",
        solution="Developed a replacement platform.",
        contributions=[
            SimpleNamespace(
                description="Established cloud deployment practices."
            )
        ],
        outcomes=[
            SimpleNamespace(
                description="Supports large-scale pricing operations."
            )
        ]
    )

    knowledge_base = SimpleNamespace(
        projects=SimpleNamespace(
            projects=[project]
        )
    )

    # Act
    result = search_projects(
        knowledge_base,
        "deployment practices"
    )

    # Assert
    assert result == [project]

def test_search_experience_matches_responsibility():
    # Arrange
    experience = SimpleNamespace(
        company="RXO",
        title="Lead Software Engineer",
        summary="Technical leadership for enterprise applications.",
        responsibilities=[
            SimpleNamespace(
                description="Own architectural decisions for a pricing platform."
            )
        ],
        achievements=[]
    )

    knowledge_base = SimpleNamespace(
        experience=SimpleNamespace(
            experience=[experience]
        )
    )

    # Act
    result = search_experience(
        knowledge_base,
        "architectural decisions"
    )

    # Assert
    assert result == [experience]


def test_search_experience_matches_achievement():
    # Arrange
    experience = SimpleNamespace(
        company="RXO",
        title="Lead Software Engineer",
        summary="Enterprise software engineering.",
        responsibilities=[],
        achievements=[
            SimpleNamespace(
                description="Assumed technical ownership of a production application."
            )
        ]
    )

    knowledge_base = SimpleNamespace(
        experience=SimpleNamespace(
            experience=[experience]
        )
    )

    # Act
    result = search_experience(
        knowledge_base,
        "technical ownership"
    )

    # Assert
    assert result == [experience]

def test_get_projects_for_skill_uses_project_skill_ids():
    skill = SimpleNamespace(
        id="azure",
        related_project_ids=[]
    )

    matching_project = SimpleNamespace(
        id="freight-pricing-platform",
        skill_ids=["azure", "dotnet"]
    )

    unrelated_project = SimpleNamespace(
        id="other-project",
        skill_ids=["python"]
    )

    knowledge_base = SimpleNamespace(
        skills=SimpleNamespace(skills=[skill]),
        projects=SimpleNamespace(
            projects=[matching_project, unrelated_project]
        )
    )

    result = get_projects_for_skill(
        knowledge_base,
        "azure"
    )

    assert result == [matching_project]


def test_get_projects_for_skill_uses_skill_project_ids():
    skill = SimpleNamespace(
        id="azure",
        related_project_ids=["cloud-migration"]
    )

    project = SimpleNamespace(
        id="cloud-migration",
        skill_ids=[]
    )

    knowledge_base = SimpleNamespace(
        skills=SimpleNamespace(skills=[skill]),
        projects=SimpleNamespace(projects=[project])
    )

    result = get_projects_for_skill(
        knowledge_base,
        "azure"
    )

    assert result == [project]


def test_get_projects_for_skill_returns_empty_for_unknown_skill():
    knowledge_base = SimpleNamespace(
        skills=SimpleNamespace(skills=[]),
        projects=SimpleNamespace(projects=[])
    )

    result = get_projects_for_skill(
        knowledge_base,
        "unknown"
    )

    assert result == []

def test_search_projects_matches_project_id():
    project = SimpleNamespace(
        id="freight-pricing-platform",
        name="Enterprise Freight Pricing Platform",
        keywords=["freight pricing"],
        summary="Enterprise pricing application",
        business_problem="Legacy application replacement",
        solution="Modernized platform",
        contributions=[],
        outcomes=[]
    )

    knowledge_base = SimpleNamespace(
        projects=SimpleNamespace(
            projects=[project]
        )
    )

    result = search_projects(
        knowledge_base,
        "freight-pricing-platform"
    )

    assert result == [project]


@pytest.mark.parametrize(
    "query",
    [
        "Darnell",
        "Gillead",
        "Darnell Gillead",
        "Mr Gillead",
        "Mr. Gillead",
        "mr gillead",
        "  MR.  GILLEAD  "
    ]
)
def test_search_experience_matches_portfolio_owner_name(query):
    knowledge_path = (
        Path(__file__).resolve().parents[1] / "knowledge"
    )

    knowledge_base = initialize_knowledge_base(knowledge_path)

    results = search_experience(knowledge_base, query)

    assert results == knowledge_base.experience.experience
