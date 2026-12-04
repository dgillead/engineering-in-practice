import logging
from collections.abc import Iterator
from contextlib import closing
from openai import APIError, OpenAI
from app.agent.runner import (
    Completed,
    RetrievalStarted,
    TextDelta,
    stream_agent
)
from app.knowledge.initialization import KnowledgeBase
from app.agent.tool_output_integrity import ToolOutputIntegrityError
import gradio as gr
from app.ui.rate_limit import SessionRateLimiter, ApiCooldown

logger = logging.getLogger(__name__)

MAX_HISTORY_MESSAGES = 10
MAX_MESSAGE_LENGTH = 2000
MAX_QUESTION_LENGTH = 500
LOADING_MESSAGE = "*Gathering relevant details...*"
INTEGRITY_ERROR_MESSAGE = (
    "The information needed to answer this question "
    "could not be verified. Please try again."
)
RATE_LIMIT_MESSAGE = (
    "You've sent several questions in a short period. "
    "Please try again in about a minute."
)
API_RATE_LIMIT_MESSAGE = (
    "The AI service is experiencing high demand right now. "
    "Please try again shortly."
)

def _normalize_history(history: list[dict]) -> list[dict]:
    normalized = []

    for message in history:
        role = message.get("role")

        # Accept only conversational message roles
        if role not in {"user", "assistant"}:
            continue

        content = message.get("content")

        # Support plain text messages
        if isinstance(content, str):
            text = content

        # Support structured Gradio content blocks
        elif isinstance(content, list):
            text = "\n".join(
                block["text"]
                for block in content
                if isinstance(block, dict)
                and block.get("type") == "text"
                and isinstance(block.get("text"), str)
            )

        else:
            continue

        text = text.strip()

        if not text:
            continue

        normalized.append({
            "role": role,
            "content": text[:MAX_MESSAGE_LENGTH]
        })

    return normalized[-MAX_HISTORY_MESSAGES:]


def create_chat_handler(
    client: OpenAI,
    knowledge_base: KnowledgeBase
):
    limiter = SessionRateLimiter(
        limit=8,
        window_seconds=60
    )
    api_cooldown = ApiCooldown(duration_seconds=30)

    def chat(message: str, history: list[dict], request: gr.Request = None) -> Iterator[str]:
        question = message.strip()

        if not question:
            yield "Please enter a question."
            return

        if len(question) > MAX_QUESTION_LENGTH:
            yield (
                f"Please keep your question under "
                f"{MAX_QUESTION_LENGTH} characters."
            )
            return

        if api_cooldown.active():
                logger.info("Chat request blocked by API cooldown")
                yield API_RATE_LIMIT_MESSAGE
                return

        if request is not None:
            session_hash = request.session_hash

            if (
                not session_hash
                or not limiter.allow(session_hash)
            ):
                logger.info("Chat request rate limited")
                yield RATE_LIMIT_MESSAGE
                return

        try:
            normalized_history = _normalize_history(history)

            events = stream_agent(
                client=client,
                knowledge_base=knowledge_base,
                question=question,
                history=normalized_history
            )

            buffer = ""

            with closing(events):
                for event in events:
                    if isinstance(event, RetrievalStarted):
                        # Only the final round's text is the answer
                        buffer = ""
                        yield LOADING_MESSAGE

                    elif isinstance(event, TextDelta):
                        buffer += event.text
                        yield buffer

                    elif isinstance(event, Completed):
                        yield event.text

        except ToolOutputIntegrityError:
            logger.warning(
                "Tool output integrity verification failed"
            )

            yield INTEGRITY_ERROR_MESSAGE

        except APIError as exc:
            error_code = getattr(exc, "code", None)
            status_code = getattr(exc, "status_code", None)

            logger.error(
                "OpenAI API failure: class=%s, type=%s, "
                "code=%s, status=%s",
                type(exc).__name__,
                exc.type,
                error_code,
                status_code
            )

            is_rate_limited = (
                error_code == "rate_limit_exceeded"
                or (
                    status_code == 429
                    and error_code != "insufficient_quota"
                    and exc.type != "insufficient_quota"
                )
            )

            if is_rate_limited:
                api_cooldown.start()
                yield API_RATE_LIMIT_MESSAGE
            else:
                yield (
                    "I couldn't process that request right now. "
                    "Please try again."
                )

        except Exception as exc:
            logger.error(
                "Agent execution failed: %s",
                type(exc).__name__
            )

            yield (
                "I couldn't process that request right now. "
                "Please try again."
            )

    return chat