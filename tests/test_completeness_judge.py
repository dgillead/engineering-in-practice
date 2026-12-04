import json
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from app.evaluation.completeness import evaluate_completeness
from app.evaluation.schemas import AnswerCompletenessEvaluation


def test_evaluator_returns_complete_result():
    # Arrange
    client = Mock()

    expected = AnswerCompletenessEvaluation(
        is_complete=True,
        missing_aspects=[],
        explanation="Both requested aspects were addressed."
    )

    client.responses.parse.return_value = SimpleNamespace(
        output_parsed=expected
    )

    question = "What positions have you held at RXO?"

    evidence = [
        {
            "tool": "search_experience",
            "result": {
                "experience": [
                    {"company": "RXO", "title": "Lead Software Engineer"}
                ]
            }
        }
    ]

    answer = "I've held a Lead Software Engineer role at RXO."

    # Act
    result = evaluate_completeness(
        client=client,
        question=question,
        retrieved_evidence=evidence,
        answer=answer
    )

    # Assert
    assert result.is_complete is True
    assert result.missing_aspects == []

    request = client.responses.parse.call_args.kwargs

    assert request["text_format"] is AnswerCompletenessEvaluation
    assert request["store"] is False

    payload = json.loads(request["input"][0]["content"])

    assert payload["question"] == question
    assert payload["retrieved_evidence"] == evidence
    assert payload["generated_answer"] == answer


def test_evaluator_returns_incomplete_result():
    # Arrange
    client = Mock()

    expected = AnswerCompletenessEvaluation(
        is_complete=False,
        missing_aspects=[
            "Contributions to the Enterprise Freight Pricing Platform"
        ],
        explanation=(
            "The answer lists employment positions but does not "
            "describe the requested project contributions."
        )
    )

    client.responses.parse.return_value = SimpleNamespace(
        output_parsed=expected
    )

    # Act
    result = evaluate_completeness(
        client=client,
        question=(
            "Which positions have you held at RXO, "
            "and what did you contribute to the "
            "Enterprise Freight Pricing Platform?"
        ),
        retrieved_evidence=[],
        answer=(
            "I've held Senior Software Engineer and "
            "Lead Software Engineer positions at RXO."
        )
    )

    # Assert
    assert result.is_complete is False
    assert len(result.missing_aspects) == 1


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
        evaluate_completeness(
            client=client,
            question="Tell me about your projects.",
            retrieved_evidence=[],
            answer="I've worked on enterprise applications."
        )
