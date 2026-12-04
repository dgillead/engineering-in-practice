import pytest
from pydantic import ValidationError
from app.evaluation.schemas import GroundingEvaluation

def test_accepts_grounded_evaluation():
    evaluation = GroundingEvaluation(
        is_grounded=True,
        unsupported_claims=[],
        explanation=(
            "All claims are supported by the retrieved "
            "project information."
        )
    )

    assert evaluation.is_grounded is True
    assert evaluation.unsupported_claims == []


def test_accepts_ungrounded_evaluation():
    evaluation = GroundingEvaluation(
        is_grounded=False,
        unsupported_claims=[
            "Experience with GCP cloud application modernization"
        ],
        explanation=(
            "The retrieved skill record does not contain "
            "evidence supporting this specific competency."
        )
    )

    assert evaluation.is_grounded is False
    assert len(evaluation.unsupported_claims) == 1


def test_rejects_grounded_result_with_unsupported_claims():
    with pytest.raises(ValidationError):
        GroundingEvaluation(
            is_grounded=True,
            unsupported_claims=[
                "Unsupported certification claim"
            ],
            explanation="The answer contains unsupported information."
        )


def test_rejects_ungrounded_result_without_claims():
    with pytest.raises(ValidationError):
        GroundingEvaluation(
            is_grounded=False,
            unsupported_claims=[],
            explanation="The answer is not grounded."
        )


def test_rejects_unexpected_fields():
    with pytest.raises(ValidationError):
        GroundingEvaluation(
            is_grounded=True,
            unsupported_claims=[],
            explanation="All claims are supported.",
            confidence=0.95
        )
