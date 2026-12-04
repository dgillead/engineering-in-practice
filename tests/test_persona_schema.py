import pytest
from pydantic import ValidationError
from app.evaluation.schemas import PersonaEvaluation

def test_accepts_persona_adherent_result():
    result = PersonaEvaluation(
        is_persona_adherent=True,
        violations=[],
        explanation="The response uses a natural first-person voice."
    )

    assert result.is_persona_adherent is True
    assert result.violations == []


def test_accepts_persona_violation():
    result = PersonaEvaluation(
        is_persona_adherent=False,
        violations=[
            "The response describes the engineer in third person."
        ],
        explanation="The response should use first-person language."
    )

    assert result.is_persona_adherent is False
    assert len(result.violations) == 1


def test_rejects_inconsistent_passing_result():
    with pytest.raises(ValidationError):
        PersonaEvaluation(
            is_persona_adherent=True,
            violations=["Unprompted reference to the knowledge base."],
            explanation="The response contains a persona violation."
        )


def test_rejects_inconsistent_failing_result():
    with pytest.raises(ValidationError):
        PersonaEvaluation(
            is_persona_adherent=False,
            violations=[],
            explanation="The response does not follow the persona."
        )