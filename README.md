This repository was created from a clean snapshot of an existing development project. The original commit history was intentionally excluded to protect private development information. All application code, tests, and evaluations are included in this public release.


# Engineering in Practice

**An AI Technical Portfolio Agent built with Python, OpenAI, and Gradio.**

[![Python Tests](https://github.com/dgillead/engineering-in-practice/actions/workflows/tests.yml/badge.svg)](https://github.com/dgillead/engineering-in-practice/actions/workflows/tests.yml)

**[Live Demo](https://ai-technical-portfolio-agent.onrender.com/)** | **[Technical Article](ARTICLE_URL)**
> **Note:** The live demo runs on Render's free tier and may take a short time to respond after being idle.

Engineering in Practice is an AI-powered portfolio agent designed to answer questions about my professional background, engineering experience, technical skills, and projects.

Rather than relying solely on a system prompt or the model's general knowledge, the application uses a curated, structured knowledge base and function-calling tools to retrieve verified information and generate grounded responses.

The project was developed as a hands-on exploration of applied AI engineering, with an emphasis on the challenges that extend beyond basic LLM integration:

- **Grounded response generation:** Retrieving relevant information while avoiding unsupported claims and project attributions.
- **Agent evaluation:** Measuring tool selection, retrieval quality, groundedness, persona adherence, and answer completeness.
- **Reliability and security:** Testing prompt-injection scenarios, enforcing tool-output integrity, and managing operational constraints such as rate limits.

The accompanying technical article, *Building an AI Agent Was Easy. Learning to Trust It Was the Hard Part*, documents the engineering challenges, failures, and lessons encountered during development.


## Features

- Conversational interface with streaming responses and multi-turn context.
- LLM-driven tool selection and execution.
- Structured knowledge retrieval across skills, projects, and professional experience.
- Pydantic-based data validation and cross-record integrity checks.
- Grounded response generation with safeguards against unsupported claims.
- Third-person portfolio assistant persona and scope enforcement.
- Tool-output integrity checks and prompt-injection defenses.
- Session rate limiting, API cooldown handling, and request limits.
- Automated tests and repeatable agent evaluation workflows.

## Technology Stack

- **Python** — Application development
- **OpenAI SDK** — Model integration and tool calling
- **Pydantic** — Data modeling and validation
- **Gradio** — Conversational web interface
- **Pytest** — Automated testing
- **GitHub Actions** — Continuous integration
- **Render** — Application hosting

## Architecture

The application is organized around four primary components:

1. **Knowledge Base:** Approved JSON records containing professional information, validated through Pydantic models.
2. **Agent:** Handles model interactions, tool selection, tool execution, and response generation.
3. **Evaluation Framework:** Measures retrieval quality, groundedness, persona adherence, response completeness, and reliability.
4. **User Interface:** Provides a streaming conversational experience through Gradio.

The agent retrieves relevant information through dedicated tools rather than exposing the entire knowledge base in every request.

## Evaluation and Reliability

The project includes automated evaluations covering:

- Tool selection accuracy
- Retrieval quality
- Response groundedness
- Persona adherence
- Answer completeness
- Multi-turn conversational behavior
- Adversarial prompt handling
- Tool-output integrity
- Reliability across repeated executions

Evaluations use deterministic assertions and structured LLM-as-judge assessments where appropriate.

The goal is to measure not only whether the agent produces an answer, but whether that answer is supported, relevant, complete, and consistent with the application's intended behavior.

## Project Structure

```text
app/
  agent/          # Agent execution and tool integration
  evaluation/     # Evaluation workflows and quality checks
  knowledge/      # Knowledge loading, retrieval, and validation
  schemas/        # Pydantic data models
  ui/             # Gradio interface and request handling

knowledge/        # Approved professional knowledge records
tests/            # Automated tests
.github/workflows # CI configuration

app.py            # Application entry point
pyproject.toml    # Project configuration and dependencies
```

## Running Locally

### Requirements

- Python 3.11 or later
- OpenAI API key

### Setup

Clone the repository and navigate to the project directory.

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the project dependencies:

```powershell
python -m pip install -e ".[dev]"
```

Create a `.env` file in the project root:

```dotenv
OPENAI_API_KEY=your_api_key_here
```

Start the application:

```powershell
python app.py
```

Open `http://127.0.0.1:7860` in your browser.

## Testing

Run the automated test suite:

```powershell
python -m pytest -v
```

Run the agent evaluation:

```powershell
python -m app.evaluation.evaluate_agent
```

Run multi-turn evaluations:

```powershell
python -m app.evaluation.evaluate_multi_turn
```

Agent evaluations make model API requests and may incur usage costs.

## Deployment

The application is hosted on Render, with GitHub Actions used for automated testing.

The OpenAI API key is configured through environment variables and is not stored in the repository.

## Limitations

- Responses depend on the coverage and accuracy of the approved knowledge base.
- Model-generated answers can still contain errors despite grounding and validation safeguards.
- Evaluations provide measurable quality signals but cannot guarantee correctness for every possible interaction.
- The application is intended for professional portfolio questions, not general-purpose assistance.

## Project Purpose

This project was developed as a practical exercise in applied AI engineering, with particular emphasis on agent architecture, tool calling, retrieval, evaluation, and production reliability.

It demonstrates an engineering approach to building AI applications that extends beyond basic prompt engineering and API integration.