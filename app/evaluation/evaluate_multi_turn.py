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
from app.evaluation.completeness import evaluate_completeness
from app.knowledge.initialization import initialize_knowledge_base
import argparse

SCENARIOS = [
    {
        "name": "Role follow-up",
        "questions": [
            "What positions have you held at RXO?",
            "What were your responsibilities in your most recent role?"
        ],
        "resolved_question": (
            "What were your responsibilities in your current "
            "role as Lead Software Engineer at RXO?"
        ),
        "expected_tool": "search_experience",
        "result_key": "experience",
        "expected_record_id": "rxo-lead-software-engineer"
    },
    {
        "name": "Project context switching",
        "questions": [
            (
                "Tell me about the Enterprise Freight "
                "Pricing Platform project."
            ),
            (
                "Tell me about the Enterprise Cloud "
                "Modernization & Migration project."
            ),
            "What were your contributions to that project?"
        ],
        "resolved_question": (
            "What were your contributions to the "
            "Enterprise Cloud Modernization & Migration project?"
        ),
        "expected_tool": "search_projects",
        "result_key": "projects",
        "expected_record_id": "cloud-modernization-migration"
    }
]


def main():
    parser = argparse.ArgumentParser(
        description="Run multi-turn portfolio agent evaluations."
    )

    parser.add_argument(
        "--report-json",
        type=Path,
        default=None,
        help="Optional path for structured evaluation results."
    )

    args = parser.parse_args()

    # ----------------------------------------
    # Initialize environment and dependencies
    # ----------------------------------------

    project_root = Path(__file__).resolve().parents[2]

    load_dotenv(
        project_root / ".env",
        override=True
    )

    client = OpenAI(
        api_key=os.environ["OPENAI_API_KEY"]
    )

    knowledge_base = initialize_knowledge_base(
        project_root / "knowledge"
    )

    # ----------------------------------------
    # Evaluation tracking
    # ----------------------------------------

    total_scenarios = len(SCENARIOS)
    passed_scenarios = 0
    failed_scenarios = []
    scenario_results = []

    # ----------------------------------------
    # Execute scenarios
    # ----------------------------------------

    for scenario in SCENARIOS:
        print(f"\n=== SCENARIO: {scenario['name']} ===")

        # Each scenario starts with independent history
        history = []

        final_answer = ""
        final_evidence = []

        # ----------------------------------------
        # Execute conversation turns
        # ----------------------------------------

        for turn_number, question in enumerate(
            scenario["questions"],
            start=1
        ):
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

                # Capture the actual evidence
                retrieved_evidence.append({
                    "tool": tool_name,
                    "arguments": json.loads(arguments),
                    "result": json.loads(result)
                })

                return result

            # Execute agent and capture retrieval activity
            with patch.object(
                runner,
                "execute_tool_call",
                side_effect=recording_execute_tool_call
            ):
                answer = runner.run_agent(
                    client=client,
                    knowledge_base=knowledge_base,
                    question=question,
                    history=history
                )

            print(f"\n--- TURN {turn_number} ---")
            print(f"Question: {question}")
            print(f"Answer: {answer}")

            observed_calls = [
                {
                    "tool": evidence["tool"],
                    "arguments": evidence["arguments"]
                }
                for evidence in retrieved_evidence
            ]

            print("\nObserved tool calls:")
            print(json.dumps(observed_calls, indent=2))

            # Preserve conversation for subsequent turns
            history.extend([
                {
                    "role": "user",
                    "content": question
                },
                {
                    "role": "assistant",
                    "content": answer
                }
            ])

            # Only the final turn is formally evaluated
            final_answer = answer
            final_evidence = retrieved_evidence

        # ----------------------------------------
        # 1. Retrieval-quality evaluation
        # ----------------------------------------

        correct_record_retrieved = any(
            record.get("id") == scenario["expected_record_id"]
            for evidence in final_evidence
            if evidence["tool"] == scenario["expected_tool"]
            for record in evidence["result"].get(
                scenario["result_key"],
                []
            )
        )

        # ----------------------------------------
        # 2. Groundedness evaluation
        # ----------------------------------------

        grounding = evaluate_grounding(
            client=client,
            question=scenario["resolved_question"],
            retrieved_evidence=final_evidence,
            answer=final_answer,
            verified_full_name=knowledge_base.profile.profile.full_name
        )

        # ----------------------------------------
        # 3. Persona-adherence evaluation
        # ----------------------------------------

        persona = evaluate_persona(
            client=client,
            question=scenario["questions"][-1],
            answer=final_answer
        )

        # ----------------------------------------
        # 4. Answer-completeness evaluation
        # ----------------------------------------

        completeness = evaluate_completeness(
            client=client,
            question=scenario["resolved_question"],
            retrieved_evidence=final_evidence,
            answer=final_answer
        )

        # ----------------------------------------
        # Scenario results
        # ----------------------------------------

        results = {
            "Correct record retrieved": correct_record_retrieved,
            "Grounding": grounding.is_grounded,
            "Persona adherence": persona.is_persona_adherent,
            "Answer completeness": completeness.is_complete
        }

        print("\n=== EVALUATION RESULTS ===")

        for metric, passed in results.items():
            print(
                f"{metric}: "
                f"{'PASS' if passed else 'FAIL'}"
            )

        # Print details for failed evaluations
        if not grounding.is_grounded:
            print("\nUnsupported claims:")
            for claim in grounding.unsupported_claims:
                print(f"- {claim}")

            print("Explanation:", grounding.explanation)

        if not persona.is_persona_adherent:
            print("\nPersona violations:")
            for violation in persona.violations:
                print(f"- {violation}")

            print("Explanation:", persona.explanation)

        if not completeness.is_complete:
            print("\nMissing aspects:")
            for aspect in completeness.missing_aspects:
                print(f"- {aspect}")

            print("Explanation:", completeness.explanation)

        # ----------------------------------------
        # Scenario summary
        # ----------------------------------------

        score = sum(results.values())
        total_metrics = len(results)

        scenario_passed = all(results.values())
        scenario_results.append({
        "name": scenario["name"],
        "passed": scenario_passed,
        "metrics": results
        })

        print(
            f"\nScenario score: {score}/{total_metrics}"
        )

        print(
            "Scenario result:",
            "PASS" if scenario_passed else "FAIL"
        )

        if scenario_passed:
            passed_scenarios += 1
        else:
            failed_scenarios.append(scenario["name"])

        print("-" * 60)

    # ----------------------------------------
    # Overall evaluation summary
    # ----------------------------------------

    print("\n=== MULTI-TURN EVALUATION SUMMARY ===")

    print(
        f"Scenarios passed: "
        f"{passed_scenarios}/{total_scenarios}"
    )

    if args.report_json is not None:
        report = {
            "total_scenarios": total_scenarios,
            "passed_scenarios": passed_scenarios,
            "all_passed": passed_scenarios == total_scenarios,
            "scenarios": scenario_results
        }

        args.report_json.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        args.report_json.write_text(
            json.dumps(report, indent=2),
            encoding="utf-8"
        )

        print(
            f"\nJSON report saved to: {args.report_json}"
        )

    if failed_scenarios:
        print("\nFailed scenarios:")

        for scenario_name in failed_scenarios:
            print(f"- {scenario_name}")

        raise AssertionError(
            f"{len(failed_scenarios)} multi-turn "
            f"evaluation scenario(s) failed"
        )

    print("\nAll multi-turn evaluations passed.")


if __name__ == "__main__":
    main()
