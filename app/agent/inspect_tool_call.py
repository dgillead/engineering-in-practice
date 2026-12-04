import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, APIStatusError

from app.agent.tools import TOOLS


def main():
    print("Starting tool call inspection...")

    # Load environment variables from the repository root
    env_path = Path(__file__).resolve().parents[2] / ".env"
    load_dotenv(dotenv_path=env_path, override=True)

    # Initialize OpenAI client with the configured API key
    client = OpenAI(
        api_key=os.environ["OPENAI_API_KEY"]
    )

    print("Sending request to OpenAI...")

    # Request that the model select our skill search tool
    response = client.responses.create(
        model="gpt-5.4-mini",
        instructions=(
            "You are an AI technical portfolio assistant. "
            "Use the available tool to look up professional skills. "
            "Extract a concise skill name or keyword from the "
            "user's question."
        ),
        input="What experience do you have working with GCP?",
        tools=TOOLS,
        tool_choice="required",
        parallel_tool_calls=False,
        store=False
    )

    print("API response received.")
    print("Response ID:", response.id)

    # Inspect the model's requested tool calls
    for item in response.output:
        print("Output type:", item.type)

        if item.type == "function_call":
            print("Tool:", item.name)
            print("Call ID:", item.call_id)
            print("Arguments:", json.loads(item.arguments))
        else:
            print("Other output:", item)


if __name__ == "__main__":
    try:
        main()

    except APIStatusError as error:
        print("API request failed.")
        print("Status code:", error.status_code)
        print("Error details:", error.body)
        print("Response body:", repr(error.response.text))
        print("Request ID:", error.request_id)

    except Exception as error:
        print(f"Unexpected error: {type(error).__name__}: {error}")
        raise
