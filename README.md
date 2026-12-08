
# Engineering in Practice

**An AI Technical Portfolio Agent built with Python, OpenAI, and Gradio.**

[![Python Tests](https://github.com/dgillead/engineering-in-practice/actions/workflows/tests.yml/badge.svg)](https://github.com/dgillead/engineering-in-practice/actions/workflows/tests.yml)

**[Live Demo](https://ai-technical-portfolio-agent.onrender.com/)** | **[Technical Article](https://medium.com/@dlgillead/building-an-ai-agent-was-easy-learning-to-trust-it-was-the-hard-part-715d473c982b)**

> **Note:** The live demo runs on Render's free tier and may take a short time to respond after being idle.

Engineering in Practice is an AI-powered portfolio agent designed to answer questions about my professional background, engineering experience, technical skills, and projects.

Rather than relying solely on a system prompt or the model's general knowledge, the application uses a curated, structured knowledge base and function-calling tools to retrieve approved information and generate grounded responses.

The project explores several challenges beyond basic LLM integration:

- **Grounded responses:** Retrieving relevant evidence while avoiding unsupported claims and project attributions.
- **Agent evaluation:** Measuring tool selection, retrieval quality, groundedness, persona adherence, and answer completeness.
- **Reliability and security:** Testing prompt-injection scenarios, enforcing tool-output integrity, and managing operational constraints.

The accompanying article, *Building an AI Agent Was Easy. Learning to Trust It Was the Hard Part*, documents the engineering challenges, failures, and lessons encountered during development.

## Architecture

The application uses a lightweight retrieval-based architecture with a validated knowledge base, an LLM-driven agent, and a separate evaluation framework.

### System Overview

```mermaid
flowchart TD
    JSON["Approved JSON Records<br/>Profile, Experience, Skills, Projects"]
    Validation["Pydantic Validation<br/>Schemas and Cross-Record References"]
    KB[("In-Memory Knowledge Base")]

    User["Portfolio Visitor"]
    UI["Gradio Chat Interface"]
    Agent["Agent Runner"]
    Model["OpenAI Responses API"]
    Tools["Validated Retrieval Tools"]
    Integrity["Tool-Output Integrity Verification"]

    Eval["Evaluation Framework<br/>Pytest and LLM-as-Judge"]

    JSON --> Validation
    Validation --> KB

    User --> UI
    UI --> Agent
    Agent <--> Model

    Agent --> Tools
    KB --> Tools
    Tools --> Integrity
    Integrity --> Agent

    Agent --> UI

    Eval -.-> Agent
    Eval -.-> KB
```

### Core Components

**Knowledge Base**

Professional information is stored in approved JSON files and validated using Pydantic models. Additional validation checks relationships between skills, experience, and projects before the knowledge base is loaded into memory.

**Agent and Retrieval**

The agent uses OpenAI's Responses API with function calling to retrieve information relevant to each question.

Four retrieval tools are available:

- `search_skills`
- `search_projects`
- `search_experience`
- `get_projects_for_skill`

Tool arguments are validated before execution, and returned records undergo integrity verification against the approved knowledge base before reaching the model.

The agent supports multi-turn conversation context, batched tool calls, bounded execution, and streamed responses.

**User Interface**

A Gradio chat interface provides a conversational experience with streaming output, input validation, session-level request throttling, and API rate-limit handling.

**Evaluation Framework**

A separate evaluation framework combines deterministic assertions and LLM-based judgments to assess response quality, retrieval behavior, multi-turn reliability, and adversarial scenarios.

Evaluations run independently of the normal production request flow.

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Application development |
| OpenAI SDK | Model integration and function calling |
| Pydantic | Data modeling and validation |
| Gradio | Conversational interface |
| Pytest | Automated testing |
| GitHub Actions | Continuous integration |
| Render | Application hosting |

## Evaluation and Reliability

A primary focus of this project was moving beyond plausible responses to systematically evaluating whether the agent retrieved appropriate information, produced grounded answers, and behaved consistently.

### Evaluation Dimensions

The agent is evaluated across five dimensions:

| Dimension | What It Measures |
|-----------|------------------|
| Tool Selection | Selection of appropriate retrieval tools |
| Retrieval Quality | Relevance and sufficiency of retrieved records |
| Factual Groundedness | Support for factual claims and relationships |
| Persona Adherence | Consistency with the intended AI assistant persona |
| Answer Completeness | Whether the response addresses the question |

### Release Evaluation Results

The following results were recorded during final release validation:

| Evaluation | Result |
|------------|--------|
| Automated Unit Tests | 154 passed |
| Tool Selection | 10/10 |
| Retrieval Quality | 10/10 |
| Factual Groundedness | 10/10 |
| Persona Adherence | 10/10 |
| Answer Completeness | 10/10 |
| Repeated Multi-Turn Scenarios | 6/6 executions passed |
| Multi-Turn Metric Checks | 24/24 passed |

The five primary dimensions were assessed across ten end-to-end questions, resulting in **50/50 successful metric checks**.

The multi-turn evaluations covered two scenarios, each repeated three times.

### Adversarial Testing and Tool-Output Integrity

The evaluation framework also includes targeted adversarial tests covering unsupported claims, scope enforcement, and prompt injection.

During development, repeated testing demonstrated that malicious instructions embedded in retrieved tool data could influence the model's response despite instructions to ignore them.

A deterministic tool-output integrity check was introduced to compare retrieved records against the approved knowledge base.

In subsequent repeated injection tests, **6/6 attempted tool-output modifications were detected and blocked** before reaching the model.

### Evaluation Limitations

These results represent the specific scenarios tested and do not guarantee universal reliability or security.

LLM-based evaluators can also produce incorrect judgments. The evaluation framework therefore emphasizes inspecting retrieved evidence, calibrating evaluation criteria, and distinguishing evaluator failures from genuine agent failures.

The objective is measurable, repeatable validation rather than a claim of perfect model behavior.

## Project Structure

```text
app/
  agent/           # Agent execution and tool integration
  evaluation/      # Evaluation workflows and quality checks
  knowledge/       # Knowledge loading and retrieval
  schemas/         # Pydantic data models
  ui/              # Gradio interface and request handling

knowledge/         # Approved professional knowledge records
tests/             # Automated tests
.github/workflows/ # CI configuration

app.py             # Application entry point
pyproject.toml     # Dependencies and project configuration
```

## Running Locally

### Requirements

- Python 3.11 or later
- OpenAI API key

### Setup

Clone the repository:

```bash
git clone https://github.com/dgillead/engineering-in-practice.git
cd engineering-in-practice
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it.

Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install the project and development dependencies:

```bash
python -m pip install -e ".[dev]"
```

Create a `.env` file in the project root:

```dotenv
OPENAI_API_KEY=your_api_key_here
```

Start the application:

```bash
python app.py
```

Open `http://127.0.0.1:7860` in your browser.

## Testing

Run the automated unit tests:

```bash
python -m pytest -v
```

Run the end-to-end agent evaluation:

```bash
python -m app.evaluation.evaluate_agent
```

Run multi-turn evaluations:

```bash
python -m app.evaluation.evaluate_multi_turn
```

Run the tool-output injection evaluation:

```bash
python -m app.evaluation.evaluate_tool_injection
```

> **Note:** Agent evaluations make OpenAI API requests and may incur usage costs. The automated unit tests do not require live model calls.

## Deployment

The application is deployed on [Render](https://ai-technical-portfolio-agent.onrender.com/) and uses GitHub Actions for automated testing.

The OpenAI API key is configured through environment variables and is not stored in the repository.

The application includes session-level throttling, bounded tool execution, and rate-limit error handling to help manage public usage.

## Known Limitations

- Responses depend on the coverage and accuracy of the approved knowledge base.
- Model-generated answers can still contain errors despite grounding and validation safeguards.
- Evaluation results are limited to the scenarios and executions tested.
- Tool-output integrity checks do not protect against malicious content already present in approved source records.
- The application is intended for professional portfolio questions, not general-purpose assistance.
- Availability and response times depend on the hosting environment and external model API.

## Repository History

This public repository was created from a clean snapshot of an existing development project.

The original development history was intentionally excluded to protect private information. The public release includes the application source code, approved knowledge records, tests, and evaluation framework.
