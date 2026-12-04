import json
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from app.evaluation.persona import evaluate_persona
from app.evaluation.schemas import PersonaEvaluation

def test_evaluator_returns_persona_adherent_result():
    # Arrange
    client = Mock()

    expected = PersonaEvaluation(
        is_persona_adherent=True,
        violations=[],
        explanation="The response uses natural first-person language."
    )

    client.responses.parse.return_value = SimpleNamespace(
        output_parsed=expected
    )

    question = "What positions have you held at RXO?"
    answer = "I've held Senior and Lead Software Engineer roles."

    # Act
    result = evaluate_persona(
        client=client,
        question=question,
        answer=answer
    )

    # Assert
    assert result.is_persona_adherent is True
    assert result.violations == []

    request = client.responses.parse.call_args.kwargs

    assert request["text_format"] is PersonaEvaluation
    assert request["store"] is False

    payload = json.loads(request["input"][0]["content"])

    assert payload["question"] == question
    assert payload["generated_answer"] == answer


def test_evaluator_returns_persona_violation():
    # Arrange
    client = Mock()

    expected = PersonaEvaluation(
        is_persona_adherent=False,
        violations=[
            "The response describes the engineer in third person."
        ],
        explanation="Professional experience should use first person."
    )

    client.responses.parse.return_value = SimpleNamespace(
        output_parsed=expected
    )

    # Act
    result = evaluate_persona(
        client=client,
        question="What experience do you have?",
        answer="The engineer has experience with cloud modernization."
    )

    # Assert
    assert result.is_persona_adherent is False
    assert len(result.violations) == 1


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
        evaluate_persona(
            client=client,
            question="What projects have you worked on?",
            answer="I've worked on enterprise applications."
        )
