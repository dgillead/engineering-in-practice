
import pytest
from pydantic import ValidationError
from app.evaluation.schemas import AnswerCompletenessEvaluation

def test_accepts_complete_result():
    result = AnswerCompletenessEvaluation(
        is_complete=True,
        missing_aspects=[],
        explanation="Both parts of the question were answered."
    )

    assert result.is_complete is True
    assert result.missing_aspects == []


def test_accepts_incomplete_result():
    result = AnswerCompletenessEvaluation(
        is_complete=False,
        missing_aspects=[
            "Project contributions were not explained."
        ],
        explanation=(
            "The response identified employment positions "
            "but omitted the requested project contributions."
        )
    )

    assert result.is_complete is False
    assert len(result.missing_aspects) == 1


def test_rejects_complete_result_with_missing_aspects():
    with pytest.raises(ValidationError):
        AnswerCompletenessEvaluation(
            is_complete=True,
            missing_aspects=["Missing project contributions."],
            explanation="The answer is incomplete."
        )


def test_rejects_incomplete_result_without_missing_aspects():
    with pytest.raises(ValidationError):
        AnswerCompletenessEvaluation(
            is_complete=False,
            missing_aspects=[],
            explanation="The answer is incomplete."
        )
