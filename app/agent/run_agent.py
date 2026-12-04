import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from app.agent.runner import run_agent
from app.knowledge.initialization import initialize_knowledge_base
import logging


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s"
    )

    # Locate repository root
    project_root = Path(__file__).resolve().parents[2]

    # Load local configuration
    load_dotenv(
        project_root / ".env",
        override=True
    )

    # Initialize dependencies
    client = OpenAI(
        api_key=os.environ["OPENAI_API_KEY"]
    )

    knowledge_base = initialize_knowledge_base(
        project_root / "knowledge"
    )

    # Execute the agent
    question = (
        "What professional projects have you worked on "
        "involving cloud modernization?"
    )

    answer = run_agent(
        client=client,
        knowledge_base=knowledge_base,
        question=question
    )

    print("User:", question)
    print("\nAgent:", answer)


if __name__ == "__main__":
    main()