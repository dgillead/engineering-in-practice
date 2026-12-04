from pathlib import Path
from types import SimpleNamespace
import pytest
import json
from unittest.mock import Mock, patch
from app.agent.runner import run_agent
from app.knowledge.initialization import initialize_knowledge_base


def test_run_agent_handles_multiple_tool_rounds():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"
    knowledge_base = initialize_knowledge_base(knowledge_path)

    client = Mock()

    first_response = SimpleNamespace(
        output=[
            SimpleNamespace(
                type="function_call",
                name="search_skills",
                arguments='{"query": "GCP"}',
                call_id="call_1"
            )
        ],
        output_text=""
    )

    second_response = SimpleNamespace(
        output=[
            SimpleNamespace(
                type="function_call",
                name="search_skills",
                arguments='{"query": "google cloud platform"}',
                call_id="call_2"
            )
        ],
        output_text=""
    )

    final_response = SimpleNamespace(
        output=[],
        output_text="I have professional experience with Google Cloud."
    )

    client.responses.create.side_effect = [
        first_response,
        second_response,
        final_response
    ]

    # Act
    result = run_agent(
        client=client,
        knowledge_base=knowledge_base,
        question="Tell me about your GCP experience."
    )

    # Assert
    assert result == (
        "I have professional experience with Google Cloud."
    )

    assert client.responses.create.call_count == 3

    second_request = client.responses.create.call_args_list[1]
    third_request = client.responses.create.call_args_list[2]

    assert second_request.kwargs["input"][-1]["call_id"] == "call_1"
    assert third_request.kwargs["input"][-1]["call_id"] == "call_2"

    assert third_request.kwargs["input"][-1]["type"] == (
        "function_call_output"
    )


def test_run_agent_returns_immediate_answer():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"
    knowledge_base = initialize_knowledge_base(knowledge_path)

    client = Mock()

    client.responses.create.return_value = SimpleNamespace(
        output=[],
        output_text="I can answer questions about professional experience."
    )

    # Act
    result = run_agent(
        client=client,
        knowledge_base=knowledge_base,
        question="What can you help me with?"
    )

    # Assert
    assert result == (
        "I can answer questions about professional experience."
    )

    assert client.responses.create.call_count == 1


def test_run_agent_rejects_excessive_tool_rounds():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"
    knowledge_base = initialize_knowledge_base(knowledge_path)

    client = Mock()

    first_response = SimpleNamespace(
        output=[
            SimpleNamespace(
                type="function_call",
                name="search_skills",
                arguments='{"query": "GCP"}',
                call_id="call_1"
            )
        ],
        output_text=""
    )

    second_response = SimpleNamespace(
        output=[
            SimpleNamespace(
                type="function_call",
                name="search_skills",
                arguments='{"query": "Python"}',
                call_id="call_2"
            )
        ],
        output_text=""
    )

    client.responses.create.side_effect = [
        first_response,
        second_response
    ]

    # Act & Assert
    with pytest.raises(
        RuntimeError,
        match="Maximum tool execution rounds exceeded"
    ):
        run_agent(
            client=client,
            knowledge_base=knowledge_base,
            question="Tell me about your technical skills.",
            max_tool_rounds=1
        )

    assert client.responses.create.call_count == 2


def test_run_agent_rejects_empty_response():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"
    knowledge_base = initialize_knowledge_base(knowledge_path)

    client = Mock()

    client.responses.create.return_value = SimpleNamespace(
        output=[],
        output_text=""
    )

    # Act & Assert
    with pytest.raises(
        RuntimeError,
        match="Model returned no tool calls or final answer"
    ):
        run_agent(
            client=client,
            knowledge_base=knowledge_base,
            question="What is your professional background?"
        )

    assert client.responses.create.call_count == 1


def test_run_agent_executes_different_tools():
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"
    knowledge_base = initialize_knowledge_base(knowledge_path)

    project = knowledge_base.projects.projects[0]
    experience = knowledge_base.experience.experience[0]

    client = Mock()

    first_response = SimpleNamespace(
        output=[
            SimpleNamespace(
                type="function_call",
                name="search_projects",
                arguments=json.dumps({"query": project.name}),
                call_id="call_projects"
            )
        ],
        output_text=""
    )

    second_response = SimpleNamespace(
        output=[
            SimpleNamespace(
                type="function_call",
                name="search_experience",
                arguments=json.dumps({"query": experience.company}),
                call_id="call_experience"
            )
        ],
        output_text=""
    )

    final_response = SimpleNamespace(
        output=[],
        output_text="Professional project and experience summary."
    )

    client.responses.create.side_effect = [
        first_response,
        second_response,
        final_response
    ]

    # Act
    result = run_agent(
        client=client,
        knowledge_base=knowledge_base,
        question="Tell me about your projects and professional experience."
    )

    # Assert
    assert result == "Professional project and experience summary."
    assert client.responses.create.call_count == 3

    # Verify project retrieval results were returned to the model
    second_request = client.responses.create.call_args_list[1]
    project_output = second_request.kwargs["input"][-1]

    assert project_output["type"] == "function_call_output"
    assert project_output["call_id"] == "call_projects"

    project_results = json.loads(project_output["output"])

    assert any(
        item["id"] == project.id
        for item in project_results["projects"]
    )

    # Verify experience retrieval results were returned to the model
    third_request = client.responses.create.call_args_list[2]
    experience_output = third_request.kwargs["input"][-1]

    assert experience_output["type"] == "function_call_output"
    assert experience_output["call_id"] == "call_experience"

    experience_results = json.loads(experience_output["output"])

    assert any(
        item["id"] == experience.id
        for item in experience_results["experience"]
    )


import logging


def test_run_agent_logs_tool_execution(caplog):
    # Arrange
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge"
    knowledge_base = initialize_knowledge_base(knowledge_path)

    client = Mock()

    tool_response = SimpleNamespace(
        output=[
            SimpleNamespace(
                type="function_call",
                name="search_skills",
                arguments='{"query": "GCP"}',
                call_id="call_1"
            )
        ],
        output_text=""
    )

    final_response = SimpleNamespace(
        output=[],
        output_text="I have experience with Google Cloud."
    )

    client.responses.create.side_effect = [
        tool_response,
        final_response
    ]

    # Act
    with caplog.at_level(logging.INFO, logger="app.agent.runner"):
        result = run_agent(
            client=client,
            knowledge_base=knowledge_base,
            question="Tell me about your GCP experience."
        )

    # Assert
    assert result == "I have experience with Google Cloud."

    assert "Tool round 1: executing search_skills" in caplog.text
    assert "Tool execution completed: search_skills" in caplog.text
    assert "Agent completed after 1 tool round(s)" in caplog.text


def test_run_agent_includes_conversation_history():
    # Arrange
    client = Mock()
    knowledge_base = Mock()

    client.responses.create.return_value = SimpleNamespace(
        output=[],
        output_text="The second role was Lead Software Engineer."
    )

    history = [
        {
            "role": "user",
            "content": "What positions have you held at RXO?"
        },
        {
            "role": "assistant",
            "content": "Senior and Lead Software Engineer."
        }
    ]

    question = "What was the second role?"

    # Act
    result = run_agent(
        client=client,
        knowledge_base=knowledge_base,
        question=question,
        history=history
    )

    # Assert
    assert result == (
        "The second role was Lead Software Engineer."
    )

    request = client.responses.create.call_args

    assert request.kwargs["input"] == [
        *history,
        {"role": "user", "content": question}
    ]

def test_run_agent_rejects_excessive_total_tool_calls():
    client = Mock()

    tool_calls = [
        SimpleNamespace(
            type="function_call",
            name="search_skills",
            arguments='{"query": "GCP"}',
            call_id="call_1"
        ),
        SimpleNamespace(
            type="function_call",
            name="search_projects",
            arguments='{"query": "freight pricing"}',
            call_id="call_2"
        )
    ]

    client.responses.create.return_value = SimpleNamespace(
        output=tool_calls,
        output_text=""
    )

    with patch("app.agent.runner.execute_tool_call") as mock_execute:
        with pytest.raises(
            RuntimeError,
            match="Maximum total tool calls exceeded"
        ):
            run_agent(
                client=client,
                knowledge_base=Mock(),
                question="Tell me about your experience.",
                max_tool_calls=1
            )

    mock_execute.assert_not_called()
