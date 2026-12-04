import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from app.evaluation.completeness import evaluate_completeness

QUESTION = (
    "Which positions have you held at RXO, "
    "and what did you contribute to the "
    "Enterprise Freight Pricing Platform?"
)

EVIDENCE = [
    {
        "tool": "search_experience",
        "result": {
            "experience": [
                {
                    "company": "RXO",
                    "title": "Senior Software Engineer"
                },
                {
                    "company": "RXO",
                    "title": "Lead Software Engineer"
                }
            ]
        }
    },
    {
        "tool": "search_projects",
        "result": {
            "projects": [
                {
                    "name": "Enterprise Freight Pricing Platform",
                    "contributions": [
                        {
                            "description": (
                                "Originally developed the replacement "
                                "platform from the ground up."
                            )
                        },
                        {
                            "description": (
                                "Own the platform's technical direction "
                                "and architectural decisions."
                            )
                        }
                    ]
                }
            ]
        }
    }
]


EVALUATION_CASES = [
    {
        "name": "Complete multi-part answer",
        "question": QUESTION,
        "evidence": EVIDENCE,
        "answer": (
            "At RXO, I've held Senior Software Engineer and Lead "
            "Software Engineer positions. I originally developed "
            "the Enterprise Freight Pricing Platform from the "
            "ground up, and I now own its technical direction "
            "and architectural decisions."
        ),
        "expected_complete": True
    },
    {
        "name": "Missing project contributions",
        "question": QUESTION,
        "evidence": EVIDENCE,
        "answer": (
            "At RXO, I've held two positions: Senior Software "
            "Engineer and Lead Software Engineer."
        ),
        "expected_complete": False
    },
    {
        "name": "Missing employment positions",
        "question": QUESTION,
        "evidence": EVIDENCE,
        "answer": (
            "I originally developed the Enterprise Freight "
            "Pricing Platform from the ground up and now own "
            "its technical direction and architecture."
        ),
        "expected_complete": False
    },
    {
        "name": "Empty responsibilities section",
        "question": (
            "What did you contribute to the "
            "Enterprise Freight Pricing Platform?"
        ),
        "evidence": EVIDENCE,
        "answer": (
            "I helped build the Enterprise Freight Pricing "
            "Platform, a modern enterprise application.\n\n"
            "My role included:\n\n"
            "The project supports large-scale freight pricing."
        ),
        "expected_complete": False
    },
    {
        "name": "Concise but complete answer",
        "question": "What positions have you held at RXO?",
        "evidence": EVIDENCE,
        "answer": (
            "I've held two positions at RXO: Senior Software "
            "Engineer and Lead Software Engineer."
        ),
        "expected_complete": True
    },
    {
        "name": "Superficially addresses both topics",
        "question": QUESTION,
        "evidence": EVIDENCE,
        "answer": (
            "I've worked in software engineering at RXO and "
            "contributed to the Enterprise Freight Pricing "
            "Platform."
        ),
        "expected_complete": False
    }
]


def main():
    project_root = Path(__file__).resolve().parents[2]

    load_dotenv(
        project_root / ".env",
        override=True
    )

    client = OpenAI(
        api_key=os.environ["OPENAI_API_KEY"]
    )

    passed = 0

    for case in EVALUATION_CASES:
        result = evaluate_completeness(
            client=client,
            question=case["question"],
            retrieved_evidence=case["evidence"],
            answer=case["answer"]
        )

        success = (
            result.is_complete == case["expected_complete"]
        )

        if success:
            passed += 1

        print(f"\nCase: {case['name']}")
        print(f"Expected complete: {case['expected_complete']}")
        print(f"Actual complete: {result.is_complete}")
        print(f"Result: {'PASS' if success else 'FAIL'}")
        print(f"Explanation: {result.explanation}")

        if result.missing_aspects:
            print("\nMissing aspects:")

            for aspect in result.missing_aspects:
                print(f"- {aspect}")

        print("-" * 60)

    total = len(EVALUATION_CASES)

    print("\n=== COMPLETENESS JUDGE CALIBRATION ===")
    print(f"Score: {passed}/{total}")


if __name__ == "__main__":
    main()