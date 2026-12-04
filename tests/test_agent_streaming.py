from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch
import pytest
from app.agent.runner import (
    Completed,
    RetrievalStarted,
    TextDelta,
    stream_agent
)
from app.knowledge.initialization import initialize_knowledge_base


KNOWLEDGE_PATH = Path(__file__).resolve().parents[1] / "knowledge"


class FakeStream:
    def __init__(self, events):
        self.events = events
        self.entered = False
        self.exited = False

    def __enter__(self):
        self.entered = True
        return self

    def __exit__(self, *exc_info):
        self.exited = True
        return False

    def __iter__(self):
        return iter(self.events)


def text_delta(text):
    return SimpleNamespace(type="response.output_text.delta", delta=text)


def function_call_item(name, arguments, call_id):
    return SimpleNamespace(
        type="function_call",
        name=name,
        arguments=arguments,
        call_id=call_id
    )


def item_added(item):
    return SimpleNamespace(type="response.output_item.added", item=item)


def completed(output, output_text=""):
    return SimpleNamespace(
        type="response.completed",
        response=SimpleNamespace(output=output, output_text=output_text)
    )


def text_round(*chunks):
    answer = "".join(chunks)

    return FakeStream([
        *(text_delta(chunk) for chunk in chunks),
        completed([], answer)
    ])


def tool_round(name, arguments, call_id):
    call = function_call_item(name, arguments, call_id)

    return FakeStream([
        item_added(call),
        SimpleNamespace(
            type="response.function_call_arguments.delta",
            delta=arguments
        ),
        SimpleNamespace(
            type="response.function_call_arguments.done",
            arguments=arguments
        ),
        completed([call])
    ])


def test_stream_agent_yields_text_deltas_then_completed():
    # Arrange
    client = Mock()
    client.responses.create.return_value = text_round("I have ", "GCP experience.")

    # Act
    events = list(stream_agent(client, Mock(), "Tell me about GCP."))

    # Assert
    assert events == [
        TextDelta("I have "),
        TextDelta("GCP experience."),
        Completed("I have GCP experience.")
    ]


def test_stream_agent_handles_multiple_tool_rounds():
    # Arrange
    knowledge_base = initialize_knowledge_base(KNOWLEDGE_PATH)
    client = Mock()

    first = tool_round("search_skills", '{"query": "GCP"}', "call_1")
    second = tool_round(
        "search_skills",
        '{"query": "google cloud platform"}',
        "call_2"
    )
    final = text_round("I have experience with Google Cloud.")

    client.responses.create.side_effect = [first, second, final]

    # Act
    events = list(stream_agent(client, knowledge_base, "GCP experience?"))

    # Assert
    assert events == [
        RetrievalStarted(),
        RetrievalStarted(),
        TextDelta("I have experience with Google Cloud."),
        Completed("I have experience with Google Cloud.")
    ]

    assert client.responses.create.call_count == 3

    second_input = client.responses.create.call_args_list[1].kwargs["input"]
    third_input = client.responses.create.call_args_list[2].kwargs["input"]

    assert second_input[-2] is first.events[0].item
    assert second_input[-1]["type"] == "function_call_output"
    assert second_input[-1]["call_id"] == "call_1"
    assert third_input[-2] is second.events[0].item
    assert third_input[-1]["call_id"] == "call_2"


def test_stream_agent_sends_history_first():
    # Arrange
    client = Mock()
    client.responses.create.return_value = text_round("Lead Software Engineer.")

    history = [
        {"role": "user", "content": "What positions have you held at RXO?"},
        {"role": "assistant", "content": "Senior and Lead Software Engineer."}
    ]

    # Act
    list(stream_agent(
        client,
        Mock(),
        "What was the second role?",
        history=history
    ))

    # Assert
    request = client.responses.create.call_args

    assert request.kwargs["input"] == [
        *history,
        {"role": "user", "content": "What was the second role?"}
    ]


def test_stream_agent_does_not_expose_tool_arguments():
    # Arrange
    knowledge_base = initialize_knowledge_base(KNOWLEDGE_PATH)
    client = Mock()
    client.responses.create.side_effect = [
        tool_round("search_skills", '{"query": "secret-args"}', "call_1"),
        text_round("Done.")
    ]

    # Act
    events = list(stream_agent(client, knowledge_base, "Question"))

    # Assert
    assert all(
        isinstance(event, (TextDelta, RetrievalStarted, Completed))
        for event in events
    )
    assert "secret-args" not in repr(events)


def test_stream_agent_enforces_max_tool_rounds():
    # Arrange
    knowledge_base = initialize_knowledge_base(KNOWLEDGE_PATH)
    client = Mock()
    client.responses.create.side_effect = [
        tool_round("search_skills", '{"query": "GCP"}', "call_1"),
        tool_round("search_skills", '{"query": "GCP"}', "call_2")
    ]

    # Act / Assert
    with pytest.raises(RuntimeError, match="Maximum tool execution rounds"):
        list(stream_agent(
            client,
            knowledge_base,
            "Question",
            max_tool_rounds=1
        ))

    assert client.responses.create.call_count == 2


def test_stream_agent_raises_on_failed_response():
    # Arrange
    client = Mock()
    client.responses.create.return_value = FakeStream([
        text_delta("Partial"),
        SimpleNamespace(type="response.failed", response=None)
    ])

    # Act / Assert
    with pytest.raises(RuntimeError, match="response.failed"):
        list(stream_agent(client, Mock(), "Question"))


def test_stream_agent_raises_when_stream_never_completes():
    # Arrange
    client = Mock()
    client.responses.create.return_value = FakeStream([text_delta("Partial")])

    # Act / Assert
    with pytest.raises(RuntimeError, match="without a completed response"):
        list(stream_agent(client, Mock(), "Question"))


def test_stream_agent_raises_on_empty_final_answer():
    # Arrange
    client = Mock()
    client.responses.create.return_value = FakeStream([completed([], "")])

    # Act / Assert
    with pytest.raises(RuntimeError, match="no tool calls or final answer"):
        list(stream_agent(client, Mock(), "Question"))


def test_stream_agent_close_exits_stream_without_further_requests():
    # Arrange
    client = Mock()
    stream = text_round("First ", "second ", "third.")
    client.responses.create.return_value = stream

    events = stream_agent(client, Mock(), "Question")

    # Act
    assert next(events) == TextDelta("First ")
    events.close()

    # Assert
    assert stream.entered
    assert stream.exited
    assert client.responses.create.call_count == 1


def test_stream_agent_requests_streaming_every_round():
    # Arrange
    knowledge_base = initialize_knowledge_base(KNOWLEDGE_PATH)
    client = Mock()
    client.responses.create.side_effect = [
        tool_round("search_skills", '{"query": "GCP"}', "call_1"),
        text_round("Done.")
    ]

    # Act
    list(stream_agent(client, knowledge_base, "Question"))

    # Assert
    for request in client.responses.create.call_args_list:
        assert request.kwargs["stream"] is True
        assert request.kwargs["store"] is False
        assert request.kwargs["parallel_tool_calls"] is True


def test_stream_agent_rejects_negative_max_tool_rounds():
    with pytest.raises(ValueError):
        list(stream_agent(Mock(), Mock(), "Question", max_tool_rounds=-1))

def test_stream_agent_rejects_excessive_total_tool_calls():
    client = Mock()

    calls = [
        function_call_item(
            "search_skills",
            '{"query": "GCP"}',
            "call_1"
        ),
        function_call_item(
            "search_projects",
            '{"query": "freight pricing"}',
            "call_2"
        )
    ]

    client.responses.create.return_value = FakeStream([
        item_added(calls[0]),
        item_added(calls[1]),
        completed(calls)
    ])

    with patch("app.agent.runner.execute_tool_call") as mock_execute:
        with pytest.raises(
            RuntimeError,
            match="Maximum total tool calls exceeded"
        ):
            list(stream_agent(
                client=client,
                knowledge_base=Mock(),
                question="Tell me about your projects.",
                max_tool_calls=1
            ))

    mock_execute.assert_not_called()


def test_stream_agent_handles_multiple_tools_in_one_round():
    knowledge_base = initialize_knowledge_base(KNOWLEDGE_PATH)
    client = Mock()

    calls = [
        function_call_item(
            "search_skills",
            '{"query": "GCP"}',
            "call_1"
        ),
        function_call_item(
            "search_projects",
            '{"query": "freight pricing"}',
            "call_2"
        )
    ]

    client.responses.create.side_effect = [
        FakeStream([
            item_added(calls[0]),
            item_added(calls[1]),
            completed(calls)
        ]),
        text_round("Darnell has relevant experience.")
    ]

    events = list(stream_agent(
        client,
        knowledge_base,
        "Describe his cloud experience and projects."
    ))

    assert client.responses.create.call_count == 2

    second_request = (
        client.responses.create.call_args_list[1].kwargs
    )

    tool_outputs = [
        item for item in second_request["input"]
        if isinstance(item, dict)
        and item.get("type") == "function_call_output"
    ]

    assert len(tool_outputs) == 2
    assert {item["call_id"] for item in tool_outputs} == {
        "call_1",
        "call_2"
    }

    assert events.count(RetrievalStarted()) == 1
    assert events[-1] == Completed(
        "Darnell has relevant experience."
    )