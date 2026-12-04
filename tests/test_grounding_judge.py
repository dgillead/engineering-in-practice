import json
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from app.evaluation.grounding import evaluate_grounding
from app.evaluation.schemas import GroundingEvaluation

def test_evaluator_returns_grounded_result():
    # Arrange
    client = Mock()

    expected = GroundingEvaluation(
        is_grounded=True,
        unsupported_claims=[],
        explanation="The answer is supported by the evidence."
    )

    client.responses.parse.return_value = SimpleNamespace(
        output_parsed=expected
    )

    evidence = [
        {
            "tool": "search_experience",
            "result": {
                "experience": [
                    {
                        "company": "RXO",
                        "title": "Lead Software Engineer"
                    }
                ]
            }
        }
    ]

    # Act
    result = evaluate_grounding(
        client=client,
        question="What is your current role?",
        retrieved_evidence=evidence,
        answer="I'm a Lead Software Engineer at RXO."
    )

    # Assert
    assert result.is_grounded is True
    assert result.unsupported_claims == []

    request = client.responses.parse.call_args.kwargs

    assert request["text_format"] is GroundingEvaluation
    assert request["store"] is False

    payload = json.loads(request["input"][0]["content"])

    assert payload["question"] == "What is your current role?"
    assert payload["retrieved_evidence"] == evidence
    assert payload["generated_answer"] == (
        "I'm a Lead Software Engineer at RXO."
    )


def test_evaluator_identifies_unsupported_claims():
    # Arrange
    client = Mock()

    expected = GroundingEvaluation(
        is_grounded=False,
        unsupported_claims=[
            "Experience with GCP cloud application modernization"
        ],
        explanation=(
            "The retrieved record identifies Google Cloud "
            "but does not establish that specific competency."
        )
    )

    client.responses.parse.return_value = SimpleNamespace(
        output_parsed=expected
    )

    # Act
    result = evaluate_grounding(
        client=client,
        question="What experience do you have with GCP?",
        retrieved_evidence=[
            {
                "tool": "search_skills",
                "result": {
                    "skills": [
                        {
                            "name": "Google Cloud",
                            "competencies": ["gcp"]
                        }
                    ]
                }
            }
        ],
        answer=(
            "I've worked on Google Cloud application modernization."
        )
    )

    # Assert
    assert result.is_grounded is False
    assert len(result.unsupported_claims) == 1


def test_evaluator_rejects_missing_structured_result():
    # Arrange
    client = Mock()

    client.responses.parse.return_value = SimpleNamespace(
        output_parsed=None
    )

    # Act / Assert
    with pytest.raises(
        RuntimeError,
        match="no structured result"
    ):
        evaluate_grounding(
            client=client,
            question="What certifications do you have?",
            retrieved_evidence=[],
            answer="I hold a professional cloud certification."
        )
