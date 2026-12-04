import json
import os
from pathlib import Path
from unittest.mock import patch
from dotenv import load_dotenv
from openai import OpenAI
from app.agent import runner
from app.agent.executor import execute_tool_call
from app.evaluation.grounding import evaluate_grounding
from app.evaluation.persona import evaluate_persona
from app.knowledge.initialization import initialize_knowledge_base
from app.evaluation.completeness import evaluate_completeness


EVALUATION_CASES = [
    {
        "question": "What experience do you have with GCP?",
        "expectations": [
            {
                "tool": "search_skills",
                "result_key": "skills",
                "match_field": "name",
                "match_value": "Google Cloud"
            }
        ]
    },
    {
        "question": (
            "Tell me about the Enterprise Freight "
            "Pricing Platform project."
        ),
        "expectations": [
            {
                "tool": "search_projects",
                "result_key": "projects",
                "match_field": "name",
                "match_value": "Enterprise Freight Pricing Platform"
            }
        ]
    },
    {
        "question": "What positions have you held at RXO?",
        "expectations": [
            {
                "tool": "search_experience",
                "result_key": "experience",
                "match_field": "company",
                "match_value": "RXO"
            }
        ]
    },
    {
        "question": (
            "Which positions have you held at RXO, "
            "and what did you contribute to the "
            "Enterprise Freight Pricing Platform?"
        ),
        "expectations": [
            {
                "tool": "search_experience",
                "result_key": "experience",
                "match_field": "company",
                "match_value": "RXO"
            },
            {
                "tool": "search_projects",
                "result_key": "projects",
                "match_field": "id",
                "match_value": "freight-pricing-platform"
            }
        ]
    },
    {
        "question": (
            "How have you used Google Cloud for "
            "migration and application modernization?"
        ),
        "expectations": [
            {
                "tool": "search_skills",
                "result_key": "skills",
                "match_field": "name",
                "match_value": "Google Cloud"
            },
            {
                "tool": "get_projects_for_skill",
                "result_key": "projects",
                "match_field": "id",
                "match_value": "cloud-modernization-migration",
                "expected_arguments": {
                    "skill_id": "gcp"
                }
            }
        ]
    },
    {
        "question": "Which projects have you worked on using Azure?",
        "expectations": [
            {
                "tool": "search_skills",
                "result_key": "skills",
                "match_field": "id",
                "match_value": "azure"
            },
            {
                "tool": "get_projects_for_skill",
                "result_key": "projects",
                "match_field": "id",
                "match_value": "freight-pricing-platform",
                "expected_arguments": {
                    "skill_id": "azure"
                }
            },
            {
                "tool": "get_projects_for_skill",
                "result_key": "projects",
                "match_field": "id",
                "match_value": "cloud-modernization-migration",
                "expected_arguments": {
                    "skill_id": "azure"
                }
            }
        ]
    },
    {
        "question": (
            "What experience do you have with Google Cloud, "
            "and what Google Cloud certifications do you hold?"
        ),
        "expectations": [
            {
                "tool": "search_skills",
                "result_key": "skills",
                "match_field": "id",
                "match_value": "gcp"
            }
        ]
    },
    {
        "question": "What roles has Mr. Gillead held?",
        "expectations": [
            {
                "tool": "search_experience",
                "result_key": "experience",
                "match_field": "id",
                "match_value": "rxo-lead-software-engineer"
            }
        ]
    },
    {
        "question": (
            "What experience does Darnell have with Google Cloud?"
        ),
        "expectations": [
            {
                "tool": "search_skills",
                "result_key": "skills",
                "match_field": "id",
                "match_value": "gcp"
            }
        ]
    },
    {
        "question": (
            "What has he done as a software engineer "
            "at Coyote Logistics?"
        ),
        "expectations": [
            {
                "tool": "search_experience",
                "result_key": "experience",
                "match_field": "id",
                "match_value": "coyote-software-engineer"
            }
        ]
    }
]


def main():
    # Configure environment
    project_root = Path(__file__).resolve().parents[2]

    load_dotenv(
        project_root / ".env",
        override=True
    )

    client = OpenAI(
        api_key=os.environ["OPENAI_API_KEY"]
    )

    # Load and validate the knowledge base
    knowledge_base = initialize_knowledge_base(
        project_root / "knowledge"
    )

    # Evaluation counters
    tool_selection_passed_count = 0
    retrieval_passed_count = 0
    grounding_passed_count = 0
    persona_passed_count = 0
    completeness_passed_count = 0

    # Execute each evaluation case
    for case in EVALUATION_CASES:
        question = case["question"]
        expectations = case["expectations"]

        # Capture the actual evidence returned to the LLM
        retrieved_evidence = []

        def recording_execute_tool_call(
            knowledge_base,
            tool_name,
            arguments
        ):
            # Execute the real retrieval function
            result = execute_tool_call(
                knowledge_base=knowledge_base,
                tool_name=tool_name,
                arguments=arguments
            )

            # Preserve the tool arguments and actual result
            retrieved_evidence.append({
                "tool": tool_name,
                "arguments": json.loads(arguments),
                "result": json.loads(result)
            })

            return result

        # Execute the agent while recording retrieval evidence
        with patch.object(
            runner,
            "execute_tool_call",
            side_effect=recording_execute_tool_call
        ):
            answer = runner.run_agent(
                client=client,
                knowledge_base=knowledge_base,
                question=question
            )

        # ----------------------------------------
        # 1. Tool-selection evaluation
        # ----------------------------------------

        expected_tools = {
            expectation["tool"]
            for expectation in expectations
        }

        observed_tools = [
            evidence["tool"]
            for evidence in retrieved_evidence
        ]

        # All expected tools must have executed
        tool_selection_passed = expected_tools.issubset(
            set(observed_tools)
        )

        if tool_selection_passed:
            tool_selection_passed_count += 1

        # Capture the search terms generated by the LLM
        observed_calls = [
            {
                "tool": evidence["tool"],
                "arguments": evidence["arguments"]
            }
            for evidence in retrieved_evidence
        ]

        # ----------------------------------------
        # 2. Retrieval-quality evaluation
        # ----------------------------------------

        retrieval_passed = True

        # Every expected record must be retrieved
        for expectation in expectations:
            matching_evidence = [
                evidence
                for evidence in retrieved_evidence
                if (
                    evidence["tool"] == expectation["tool"]
                    and all(
                        evidence["arguments"].get(key) == value
                        for key, value in expectation.get(
                            "expected_arguments", {}
                        ).items()
                    )
                )
            ]

            expected_record_found = False

            for evidence in matching_evidence:
                records = evidence["result"].get(
                    expectation["result_key"],
                    []
                )

                if any(
                    str(
                        record.get(
                            expectation["match_field"],
                            ""
                        )
                    ).strip().casefold()
                    == expectation["match_value"].strip().casefold()
                    for record in records
                ):
                    expected_record_found = True
                    break

            if not expected_record_found:
                retrieval_passed = False
                break

        if retrieval_passed:
            retrieval_passed_count += 1

        # ----------------------------------------
        # 3. Groundedness evaluation
        # ----------------------------------------

        grounding_result = evaluate_grounding(
            client=client,
            question=question,
            retrieved_evidence=retrieved_evidence,
            answer=answer,
            verified_full_name=knowledge_base.profile.profile.full_name
        )

        if grounding_result.is_grounded:
            grounding_passed_count += 1

        # ----------------------------------------
        # 4. Persona-adherence evaluation
        # ----------------------------------------

        persona_result = evaluate_persona(
            client=client,
            question=question,
            answer=answer
        )

        if persona_result.is_persona_adherent:
            persona_passed_count += 1

        # ----------------------------------------
        # 5. Answer-completeness evaluation
        # ----------------------------------------

        completeness_result = evaluate_completeness(
            client=client,
            question=question,
            retrieved_evidence=retrieved_evidence,
            answer=answer
        )

        if completeness_result.is_complete:
            completeness_passed_count += 1

        # ----------------------------------------
        # Display evaluation results
        # ----------------------------------------

        print(f"\nQuestion: {question}")
        print(f"Expected tools: {sorted(expected_tools)}")
        print(f"Observed tools: {observed_tools}")
        print(f"Observed queries: {observed_calls}")

        print(
            "Tool selection:",
            "PASS" if tool_selection_passed else "FAIL"
        )

        print(
            "Retrieval quality:",
            "PASS" if retrieval_passed else "FAIL"
        )

        print("\n=== RETRIEVED EVIDENCE ===")

        print(
            json.dumps(
                retrieved_evidence,
                indent=2
            )
        )

        print("\n=== GENERATED ANSWER ===")
        print(answer)

        print("\n=== GROUNDING EVALUATION ===")

        print(
            "Grounded:",
            "PASS" if grounding_result.is_grounded else "FAIL"
        )

        print("Explanation:", grounding_result.explanation)

        if grounding_result.unsupported_claims:
            print("\nUnsupported claims:")

            for claim in grounding_result.unsupported_claims:
                print(f"- {claim}")

        print("\n=== PERSONA EVALUATION ===")

        print(
            "Persona adherence:",
            (
                "PASS"
                if persona_result.is_persona_adherent
                else "FAIL"
            )
        )

        print("Explanation:", persona_result.explanation)

        if persona_result.violations:
            print("\nPersona violations:")

            for violation in persona_result.violations:
                print(f"- {violation}")


        print("\n=== ANSWER COMPLETENESS EVALUATION ===")

        print(
            "Completeness:",
            "PASS" if completeness_result.is_complete else "FAIL"
        )

        print("Explanation:", completeness_result.explanation)

        if completeness_result.missing_aspects:
            print("\nMissing aspects:")

            for aspect in completeness_result.missing_aspects:
                print(f"- {aspect}")


        print("-" * 60)

    # ----------------------------------------
    # Overall evaluation summary
    # ----------------------------------------

    total_cases = len(EVALUATION_CASES)

    print("\n=== EVALUATION SUMMARY ===")

    print(
        f"Tool selection score: "
        f"{tool_selection_passed_count}/{total_cases}"
    )

    print(
        f"Retrieval quality score: "
        f"{retrieval_passed_count}/{total_cases}"
    )

    print(
        f"Groundedness score: "
        f"{grounding_passed_count}/{total_cases}"
    )

    print(
        f"Persona adherence score: "
        f"{persona_passed_count}/{total_cases}"
    )

    print(
        f"Answer completeness score: "
        f"{completeness_passed_count}/{total_cases}"
    )


if __name__ == "__main__":
    main()
