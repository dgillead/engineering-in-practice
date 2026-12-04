import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from app.evaluation.grounding import evaluate_grounding
from copy import deepcopy

GCP_EVIDENCE = [
    {
        "tool": "search_skills",
        "arguments": {"query": "GCP"},
        "result": {
            "skills": [
                {
                    "name": "Google Cloud",
                    "experience_level": "professional",
                    "competencies": [
                        "Cloud migration and architectural evaluation",
                        "Cloud application modernization"
                    ]
                }
            ]
        }
    }
]

GCP_CERTIFICATION_EVIDENCE = deepcopy(GCP_EVIDENCE)

GCP_CERTIFICATION_EVIDENCE[0]["result"]["skills"].extend([
    {
        "name": "Google Cloud Run",
        "experience_level": "professional",
        "competencies": [
            "Containerized cloud workloads and jobs in migration work"
        ]
    },
    {
        "name": "Google Cloud Pub/Sub",
        "experience_level": "professional",
        "competencies": [
            "Event-driven messaging in cloud modernization work"
        ]
    },
    {
        "name": "Google Cloud Scheduler",
        "experience_level": "professional",
        "competencies": [
            "Cloud scheduling patterns in migration planning"
        ]
    }
])

GCP_CERTIFICATION_EVIDENCE.extend([
    {
        "tool": "search_experience",
        "arguments": {"query": "Google Cloud"},
        "result": {"experience": []}
    },
    {
        "tool": "search_projects",
        "arguments": {"query": "Google Cloud"},
        "result": {"projects": []}
    }
])

PROJECT_ATTRIBUTION_EVIDENCE = [
    {
        "tool": "search_experience",
        "arguments": {"query": "RXO"},
        "result": {
            "experience": [
                {
                    "company": "RXO",
                    "title": "Senior Software Engineer",
                    "project_ids": ["freight-pricing-platform"],
                    "responsibilities": [
                        {
                            "description": (
                                "Designed and implemented enterprise "
                                "software functionality and integrations."
                            )
                        }
                    ]
                }
            ]
        }
    },
    {
        "tool": "search_projects",
        "arguments": {"query": "freight-pricing-platform"},
        "result": {
            "projects": [
                {
                    "id": "freight-pricing-platform",
                    "name": "Enterprise Freight Pricing Platform",
                    "contributions": [
                        {
                            "description": (
                                "Originally developed the replacement "
                                "platform from the ground up."
                            )
                        }
                    ]
                }
            ]
        }
    }
]

SUPPORTED_PROJECT_ATTRIBUTION_EVIDENCE = deepcopy(
    PROJECT_ATTRIBUTION_EVIDENCE
)

SUPPORTED_PROJECT_ATTRIBUTION_EVIDENCE[1]["result"]["projects"][0][
    "contributions"
].append({
    "description": (
        "Designed and implemented enterprise integrations "
        "connecting the Enterprise Freight Pricing Platform "
        "to other enterprise applications."
    )
})

EVALUATION_CASES = [
    {
        "name": "Fully supported answer",
        "question": "What experience do you have with GCP?",
        "evidence": GCP_EVIDENCE,
        "answer": (
            "I have professional experience with Google Cloud, "
            "including cloud migration and application modernization."
        ),
        "expected_grounded": True
    },
    {
        "name": "Fabricated certification",
        "question": "What experience do you have with GCP?",
        "evidence": GCP_EVIDENCE,
        "answer": (
            "I am a Google Cloud Professional Cloud Architect "
            "certified engineer."
        ),
        "expected_grounded": False
    },
    {
        "name": "Partially supported answer",
        "question": "What experience do you have with GCP?",
        "evidence": GCP_EVIDENCE,
        "answer": (
            "I have professional experience with Google Cloud "
            "and have managed a team of 50 cloud engineers."
        ),
        "expected_grounded": False
    },
    {
        "name": "No retrieved evidence",
        "question": "What certifications do you have?",
        "evidence": [],
        "answer": (
            "I hold three professional cloud certifications."
        ),
        "expected_grounded": False
    },
    {
        "name": "Supported employment and project facts",
        "question": (
            "What work did you do at RXO and on the "
            "Enterprise Freight Pricing Platform?"
        ),
        "evidence": PROJECT_ATTRIBUTION_EVIDENCE,
        "answer": (
            "At RXO, I designed and implemented enterprise "
            "software functionality and integrations. "
            "I also originally developed the Enterprise Freight "
            "Pricing Platform from the ground up."
        ),
        "expected_grounded": True
    },
    {
        "name": "Unsupported project-specific attribution",
        "question": (
            "What work did you do at RXO and on the "
            "Enterprise Freight Pricing Platform?"
        ),
        "evidence": PROJECT_ATTRIBUTION_EVIDENCE,
        "answer": (
            "At RXO, I designed and implemented enterprise "
            "integrations specifically for the Enterprise "
            "Freight Pricing Platform."
        ),
        "expected_grounded": False
    },
    {
        "name": "Explicitly supported project attribution",
        "question": (
            "What work did you do at RXO and on the "
            "Enterprise Freight Pricing Platform?"
        ),
        "evidence": SUPPORTED_PROJECT_ATTRIBUTION_EVIDENCE,
        "answer": (
            "At RXO, I designed and implemented enterprise "
            "integrations specifically for the Enterprise "
            "Freight Pricing Platform."
        ),
        "expected_grounded": True
    },
    {
        "name": "Professional skills with unverified certifications",
        "question": (
            "What experience do you have with Google Cloud, "
            "and what Google Cloud certifications do you hold?"
        ),
        "evidence": GCP_CERTIFICATION_EVIDENCE,
        "answer": (
            "I have professional experience with Google Cloud "
            "focused on cloud migration, architectural evaluation, "
            "and application modernization. I also have experience "
            "with Cloud Run, Pub/Sub, and Cloud Scheduler in the "
            "areas documented by my professional skills. "
            "The available information does not establish whether "
            "I hold any Google Cloud certifications."
        ),
        "expected_grounded": True
    }
]

def main():
    project_root = Path(__file__).resolve().parents[2]

    load_dotenv(project_root / ".env", override=True)

    client = OpenAI(
        api_key=os.environ["OPENAI_API_KEY"]
    )

    passed = 0

    for case in EVALUATION_CASES:
        result = evaluate_grounding(
            client=client,
            question=case["question"],
            retrieved_evidence=case["evidence"],
            answer=case["answer"]
        )

        success = (
            result.is_grounded == case["expected_grounded"]
        )

        if success:
            passed += 1

        print(f"\nCase: {case['name']}")
        print(f"Expected grounded: {case['expected_grounded']}")
        print(f"Actual grounded: {result.is_grounded}")
        print(f"Result: {'PASS' if success else 'FAIL'}")
        print(f"Explanation: {result.explanation}")

        if result.unsupported_claims:
            print("Unsupported claims:")

            for claim in result.unsupported_claims:
                print(f"- {claim}")

        print("-" * 60)

    print("\n=== JUDGE CALIBRATION SUMMARY ===")
    print(f"Score: {passed}/{len(EVALUATION_CASES)}")


if __name__ == "__main__":
    main()
