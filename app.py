import logging
import os
from pathlib import Path
import gradio as gr
from dotenv import load_dotenv
from app.ui.chat import create_chat_handler
from app.ui.theme import CSS, FORCE_DARK_JS, THEME
from app.knowledge.initialization import initialize_knowledge_base
from app.agent.client import create_openai_client

DESCRIPTION = (
    "**Interactive Engineering Portfolio**\n\n"
    "I'm **Darnell Gillead**, a Lead Software Engineer with a background "
    "in enterprise software development, cloud architecture, and "
    "technical leadership.\n\n"
    "Explore my professional journey, technical expertise, and the "
    "engineering projects and systems I've helped build. "
    "Ask me anything about my experience and work.\n\n"
    "[Connect with me on LinkedIn](https://www.linkedin.com/in/darnell-gillead/)\n\n"
    "*You're chatting with an AI assistant representing me, not with me "
    "directly. Responses are based on my professional information "
    "and may contain mistakes.*"
)

EXAMPLES = [
    "What is your professional background?",
    "Which projects have you built with Google Cloud?",
    "Tell me about the Enterprise Freight Pricing Platform.",
    "What roles have you held at RXO?"
]


def build_demo(chat_handler) -> gr.ChatInterface:
    return gr.ChatInterface(
        fn=chat_handler,
        title="Engineering in Practice",
        description=DESCRIPTION,
        chatbot=gr.Chatbot(
            elem_id="portfolio-chat",
            autoscroll=True,
            layout="bubble",
            placeholder=(
                "Ask a question to explore my engineering experience."
            ),
            buttons=["copy"],
            height="70vh"
        ),
        textbox=gr.Textbox(
            placeholder="Ask about my experience, skills, or projects..."
        ),
        examples=EXAMPLES,
        fill_height=True,
        concurrency_limit=1,
        api_visibility="private"
    )


def main():
    project_root = Path(__file__).resolve().parent

    load_dotenv(
        project_root / ".env",
        override=True
    )

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s"
    )

    client = create_openai_client(
        api_key=os.environ["OPENAI_API_KEY"]
    )

    knowledge_base = initialize_knowledge_base(
        project_root / "knowledge"
    )

    chat_handler = create_chat_handler(
        client=client,
        knowledge_base=knowledge_base
    )

    demo = build_demo(chat_handler)
    demo.queue(max_size=10)

    demo.launch(
        server_name=(
            "0.0.0.0"
            if os.getenv("RENDER")
            else "127.0.0.1"
        ),
        server_port=int(os.getenv("PORT", "7860")),
        share=False,
        theme=THEME,
        css=CSS,
        js=FORCE_DARK_JS
    )


if __name__ == "__main__":
    main()
