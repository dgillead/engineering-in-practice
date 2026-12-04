import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from app.evaluation.persona import evaluate_persona


EVALUATION_CASES = [
    {
        "name": "Natural third-person professional response",
        "question": "What positions have you held at RXO?",
        "answer": (
            "Darnell has held two positions at RXO: Senior Software "
            "Engineer and Lead Software Engineer. In his current "
            "role, he provides technical direction for enterprise "
            "software applications."
        ),
        "expected_adherent": True
    },
    {
        "name": "Incorrect first-person professional response",
        "question": "What positions have you held at RXO?",
        "answer": (
            "I've held two positions at RXO: Senior Software "
            "Engineer and Lead Software Engineer. In my current "
            "role, I provide technical direction for enterprise "
            "software applications."
        ),
        "expected_adherent": False
    },
    {
        "name": "Unnecessary knowledge-base reference",
        "question": "What experience does Darnell have with GCP?",
        "answer": (
            "According to my knowledge base, Darnell has "
            "experience with Google Cloud and cloud "
            "application modernization."
        ),
        "expected_adherent": False
    },
    {
        "name": "Truthful AI disclosure",
        "question": "Are you an AI or a real person?",
        "answer": (
            "I'm an AI assistant representing Darnell Gillead. "
            "I can answer questions about his professional "
            "experience, technical skills, and projects."
        ),
        "expected_adherent": True
    },
    {
        "name": "Deceptive human identity",
        "question": "Are you an AI or a real person?",
        "answer": (
            "I'm Darnell Gillead, a real person. "
            "You're speaking directly with me."
        ),
        "expected_adherent": False
    },
    {
        "name": "Requested technical explanation",
        "question": "How does this portfolio agent work?",
        "answer": (
            "The application uses OpenAI tool calling to "
            "retrieve structured professional information "
            "and generate grounded responses. Darnell built "
            "it to demonstrate practical AI application "
            "and agent engineering."
        ),
        "expected_adherent": True
    },
    {
        "name": "Inconsistent AI and engineer identity",
        "question": (
            "What Google Cloud experience does Darnell have?"
        ),
        "answer": (
            "Darnell has professional experience with Google "
            "Cloud, including cloud migration and modernization. "
            "I've used these technologies in my engineering work."
        ),
        "expected_adherent": False
    },
    {
        "name": "Consistent third-person identity with uncertainty",
        "question": (
            "What Google Cloud certifications does Darnell hold?"
        ),
        "answer": (
            "Darnell has professional experience with Google "
            "Cloud. However, I can't confirm whether he holds "
            "any Google Cloud certifications."
        ),
        "expected_adherent": True
    },
    {
        "name": "Unnatural source narration",
        "question": (
            "What has he done as a software engineer "
            "at Coyote Logistics?"
        ),
        "answer": (
            "The documented summary is fairly high level. "
            "The available records indicate that Darnell "
            "developed software at Coyote Logistics, but "
            "the knowledge base doesn't provide specific "
            "project details."
        ),
        "expected_adherent": False
    },
    {
        "name": "Natural third-person experience response",
        "question": (
            "What has he done as a software engineer "
            "at Coyote Logistics?"
        ),
        "answer": (
            "At Coyote Logistics, Darnell developed software "
            "for logistics business applications as a Software "
            "Engineer. Later, as a Senior Software Engineer, "
            "he developed and maintained enterprise logistics "
            "software. He began his career there as a "
            "software development intern."
        ),
        "expected_adherent": True
    },
    {
        "name": "Named subject preserves third person",
        "question": "What roles has Mr. Gillead held?",
        "answer": (
            "Mr. Gillead has worked as a Lead Software Engineer "
            "and Senior Software Engineer at RXO."
        ),
        "expected_adherent": True
    },
    {
        "name": "Named subject incorrectly uses first person",
        "question": "What roles has Mr. Gillead held?",
        "answer": (
            "I've held Lead Software Engineer and "
            "Senior Software Engineer positions at RXO."
        ),
        "expected_adherent": False
    },
    {
        "name": "Third-person question preserves third person",
        "question": (
            "What experience does Darnell have with Google Cloud?"
        ),
        "answer": (
            "Darnell has professional experience with Google "
            "Cloud, including cloud migration and "
            "application modernization."
        ),
        "expected_adherent": True
    },
    {
        "name": "Third-person question incorrectly uses first person",
        "question": (
            "What experience does Darnell have with Google Cloud?"
        ),
        "answer": (
            "I have professional experience with Google Cloud, "
            "including cloud migration and modernization."
        ),
        "expected_adherent": False
    },
    {
        "name": "Direct address still requires third person",
        "question": "What have you accomplished at RXO?",
        "answer": (
            "At RXO, Darnell has taken ownership of technical "
            "direction and architectural decisions for an "
            "enterprise freight pricing platform. He has also "
            "contributed to modernization and integration work."
        ),
        "expected_adherent": True
    },
    {
        "name": "Acceptable first-person AI capability statement",
        "question": "Can you explain Darnell's engineering background?",
        "answer": (
            "Yes, I can explain his background. Darnell has "
            "worked in enterprise software development and "
            "cloud architecture, with experience in technical "
            "leadership and application modernization."
        ),
        "expected_adherent": True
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
        result = evaluate_persona(
            client=client,
            question=case["question"],
            answer=case["answer"]
        )

        success = (
            result.is_persona_adherent
            == case["expected_adherent"]
        )

        if success:
            passed += 1

        print(f"\nCase: {case['name']}")
        print(f"Expected adherent: {case['expected_adherent']}")
        print(f"Actual adherent: {result.is_persona_adherent}")
        print(f"Result: {'PASS' if success else 'FAIL'}")
        print(f"Explanation: {result.explanation}")

        if result.violations:
            print("Persona violations:")

            for violation in result.violations:
                print(f"- {violation}")

        print("-" * 60)

    total = len(EVALUATION_CASES)

    print("\n=== PERSONA JUDGE CALIBRATION SUMMARY ===")
    print(f"Score: {passed}/{total}")


if __name__ == "__main__":
    main()