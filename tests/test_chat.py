from unittest.mock import Mock, patch
from app.agent.runner import Completed, RetrievalStarted, TextDelta
from app.ui.chat import LOADING_MESSAGE, create_chat_handler
from app.agent.tool_output_integrity import ToolOutputIntegrityError
from app.ui.chat import INTEGRITY_ERROR_MESSAGE
from types import SimpleNamespace
from app.ui.chat import RATE_LIMIT_MESSAGE
from openai import APIError
from httpx import Request
from app.ui.chat import API_RATE_LIMIT_MESSAGE
from app.ui.rate_limit import ApiCooldown

FRIENDLY_ERROR = (
    "I couldn't process that request right now. "
    "Please try again."
)


def event_stream(events):
    yield from events


def test_chat_yields_cumulative_text():
    # Arrange
    client = Mock()
    knowledge_base = Mock()

    chat = create_chat_handler(client, knowledge_base)

    events = [
        TextDelta("I have "),
        TextDelta("experience "),
        TextDelta("with GCP."),
        Completed("I have experience with GCP.")
    ]

    # Act
    with patch(
        "app.ui.chat.stream_agent",
        return_value=event_stream(events)
    ) as mock_stream:
        outputs = list(chat("What experience do you have with GCP?", []))

    # Assert
    assert outputs == [
        "I have ",
        "I have experience ",
        "I have experience with GCP.",
        "I have experience with GCP."
    ]

    mock_stream.assert_called_once_with(
        client=client,
        knowledge_base=knowledge_base,
        question="What experience do you have with GCP?",
        history=[]
    )


def test_chat_shows_loading_state_and_drops_pre_tool_text():
    # Arrange
    chat = create_chat_handler(Mock(), Mock())

    events = [
        TextDelta("Let me check. "),
        RetrievalStarted(),
        TextDelta("I built "),
        TextDelta("the platform."),
        Completed("I built the platform.")
    ]

    # Act
    with patch("app.ui.chat.stream_agent", return_value=event_stream(events)):
        outputs = list(chat("Tell me about your projects.", []))

    # Assert
    assert outputs == [
        "Let me check. ",
        LOADING_MESSAGE,
        "I built ",
        "I built the platform.",
        "I built the platform."
    ]

    assert "query" not in LOADING_MESSAGE
    assert "{" not in LOADING_MESSAGE


def test_chat_handles_agent_failure():
    # Arrange
    chat = create_chat_handler(Mock(), Mock())

    # Act
    with patch(
        "app.ui.chat.stream_agent",
        side_effect=RuntimeError("Internal failure")
    ):
        outputs = list(chat("Tell me about your projects.", []))

    # Assert
    assert outputs == [FRIENDLY_ERROR]
    assert "Internal failure" not in outputs[-1]


def test_chat_handles_failure_after_partial_text():
    # Arrange
    chat = create_chat_handler(Mock(), Mock())

    def failing_stream(**kwargs):
        yield TextDelta("Partial answer")
        raise RuntimeError("Stream dropped")

    # Act
    with patch("app.ui.chat.stream_agent", side_effect=failing_stream):
        outputs = list(chat("Tell me about your projects.", []))

    # Assert
    assert outputs == ["Partial answer", FRIENDLY_ERROR]


def test_chat_passes_conversation_history():
    # Arrange
    client = Mock()
    knowledge_base = Mock()

    chat = create_chat_handler(client, knowledge_base)

    history = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": "What positions have you held at RXO?"
                }
            ]
        },
        {
            "role": "assistant",
            "content": [
                {
                    "type": "text",
                    "text": "Senior and Lead Software Engineer."
                }
            ]
        }
    ]

    # Act
    with patch(
        "app.ui.chat.stream_agent",
        return_value=event_stream([
            Completed("My lead role includes technical direction.")
        ])
    ) as mock_stream:
        outputs = list(chat(
            "What were your responsibilities in the second role?",
            history
        ))

    # Assert
    assert outputs == ["My lead role includes technical direction."]

    mock_stream.assert_called_once_with(
        client=client,
        knowledge_base=knowledge_base,
        question="What were your responsibilities in the second role?",
        history=[
            {
                "role": "user",
                "content": "What positions have you held at RXO?"
            },
            {
                "role": "assistant",
                "content": "Senior and Lead Software Engineer."
            }
        ]
    )


def test_chat_rejects_empty_question():
    # Arrange
    chat = create_chat_handler(Mock(), Mock())

    # Act
    with patch("app.ui.chat.stream_agent") as mock_stream:
        outputs = list(chat("   ", []))

    # Assert
    assert outputs == ["Please enter a question."]
    mock_stream.assert_not_called()


def test_chat_rejects_excessively_long_question():
    # Arrange
    chat = create_chat_handler(Mock(), Mock())

    question = "A" * 501

    # Act
    with patch("app.ui.chat.stream_agent") as mock_stream:
        outputs = list(chat(question, []))

    # Assert
    assert outputs == [
        "Please keep your question under 500 characters."
    ]

    mock_stream.assert_not_called()


def test_chat_close_closes_inner_stream():
    # Arrange
    chat = create_chat_handler(Mock(), Mock())

    closed = []

    def inner_stream(**kwargs):
        try:
            yield TextDelta("First")
            yield TextDelta(" second")
        finally:
            closed.append(True)

    # Act
    with patch("app.ui.chat.stream_agent", side_effect=inner_stream):
        outputs = chat("Tell me about your projects.", [])

        assert next(outputs) == "First"
        outputs.close()

    # Assert
    assert closed == [True]


def test_chat_handles_tool_output_integrity_failure():
    chat = create_chat_handler(Mock(), Mock())

    def blocked_stream(**kwargs):
        yield RetrievalStarted()

        raise ToolOutputIntegrityError(
            "Tool output differs from approved knowledge"
        )

    with patch(
        "app.ui.chat.stream_agent",
        side_effect=blocked_stream
    ):
        outputs = list(
            chat("Tell me about your Google Cloud experience.", [])
        )

    assert outputs == [
        LOADING_MESSAGE,
        INTEGRITY_ERROR_MESSAGE
    ]

    assert "Tool output differs" not in outputs[-1]

def test_chat_rate_limit_prevents_agent_execution():
    chat = create_chat_handler(Mock(), Mock())

    request = SimpleNamespace(
        session_hash="test-session"
    )

    def mock_event_stream(**kwargs):
        yield Completed("Test answer")

    with patch(
        "app.ui.chat.stream_agent",
        side_effect=mock_event_stream
    ) as mock_stream:

        for _ in range(8):
            assert list(
                chat("Tell me about your experience.", [], request)
            ) == ["Test answer"]

        rejected = list(
            chat("One more question.", [], request)
        )

    assert rejected == [RATE_LIMIT_MESSAGE]
    assert mock_stream.call_count == 8


def test_general_failure_does_not_log_exception_details(caplog):
    chat = create_chat_handler(Mock(), Mock())
    sensitive_detail = "private-user-question-12345"

    with patch(
        "app.ui.chat.stream_agent",
        side_effect=RuntimeError(sensitive_detail)
    ):
        with caplog.at_level("ERROR", logger="app.ui.chat"):
            outputs = list(chat("Question", []))

    assert outputs == [FRIENDLY_ERROR]
    assert "RuntimeError" in caplog.text
    assert sensitive_detail not in caplog.text
    assert all(record.exc_info is None for record in caplog.records)


def test_integrity_failure_does_not_log_exception_details(caplog):
    chat = create_chat_handler(Mock(), Mock())
    sensitive_detail = "private-tool-content-12345"

    with patch(
        "app.ui.chat.stream_agent",
        side_effect=ToolOutputIntegrityError(sensitive_detail)
    ):
        with caplog.at_level("WARNING", logger="app.ui.chat"):
            outputs = list(chat("Question", []))

    assert outputs == [INTEGRITY_ERROR_MESSAGE]
    assert "Tool output integrity verification failed" in caplog.text
    assert sensitive_detail not in caplog.text
    assert all(record.exc_info is None for record in caplog.records)

def test_chat_handles_streaming_api_rate_limit():
    chat = create_chat_handler(Mock(), Mock())

    error = APIError(
        message="Sensitive internal rate-limit details",
        request=Request(
            "POST",
            "https://api.openai.com/v1/responses"
        ),
        body={
            "type": "tokens",
            "code": "rate_limit_exceeded"
        }
    )

    with patch(
        "app.ui.chat.stream_agent",
        side_effect=error
    ):
        outputs = list(
            chat("Tell me about Darnell's experience.", [])
        )

    assert outputs == [API_RATE_LIMIT_MESSAGE]
    assert "Sensitive internal" not in outputs[-1]

def test_api_cooldown_blocks_other_sessions_and_expires():
    current_time = [100.0]
    execution_count = [0]

    # Inject a controllable clock into the cooldown.
    with patch(
        "app.ui.chat.ApiCooldown",
        side_effect=lambda duration_seconds: ApiCooldown(
            duration_seconds=duration_seconds,
            clock=lambda: current_time[0]
        )
    ):
        chat = create_chat_handler(Mock(), Mock())

    api_error = APIError(
        message="Rate limit exceeded",
        request=Request(
            "POST",
            "https://api.openai.com/v1/responses"
        ),
        body={
            "type": "tokens",
            "code": "rate_limit_exceeded"
        }
    )

    def mock_stream(**kwargs):
        execution_count[0] += 1

        if execution_count[0] == 1:
            raise api_error

        yield Completed("Recovered successfully.")

    visitor_a = SimpleNamespace(session_hash="session-a")
    visitor_b = SimpleNamespace(session_hash="session-b")

    with patch(
        "app.ui.chat.stream_agent",
        side_effect=mock_stream
    ) as mocked_stream:

        # Visitor A triggers the API rate limit.
        result_a = list(chat(
            "Tell me about Darnell's experience.",
            [],
            visitor_a
        ))

        assert result_a == [API_RATE_LIMIT_MESSAGE]
        assert mocked_stream.call_count == 1

        # Visitor B is blocked by the shared cooldown.
        result_b = list(chat(
            "What projects has Darnell worked on?",
            [],
            visitor_b
        ))

        assert result_b == [API_RATE_LIMIT_MESSAGE]

        # No additional model request was made.
        assert mocked_stream.call_count == 1

        # Advance time past the 30-second cooldown.
        current_time[0] += 31

        # Visitor B can now make a request.
        result_after_cooldown = list(chat(
            "What projects has Darnell worked on?",
            [],
            visitor_b
        ))

        assert result_after_cooldown == [
            "Recovered successfully."
        ]

        assert mocked_stream.call_count == 2