import argparse
import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

def percentage(passed: int, total: int) -> float:
    if total == 0:
        return 0.0

    return round((passed / total) * 100, 1)


def run_evaluation(run_number: int, output_dir: Path) -> dict:
    report_path = output_dir / f"run-{run_number}.json"
    log_path = output_dir / f"run-{run_number}.log"

    command = [
        sys.executable,
        "-m",
        "app.evaluation.evaluate_multi_turn",
        "--report-json",
        str(report_path)
    ]

    process = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False
    )

    # Preserve console output for troubleshooting.
    log_path.write_text(
        process.stdout + "\n" + process.stderr,
        encoding="utf-8"
    )

    report = None

    if report_path.exists():
        try:
            report = json.loads(
                report_path.read_text(encoding="utf-8")
            )
        except (json.JSONDecodeError, OSError) as exc:
            print(f"Unable to read run {run_number} report: {exc}")

    # Both the process and evaluation report must indicate success.
    passed = (
        process.returncode == 0
        and report is not None
        and report.get("all_passed") is True
    )

    return {
        "run": run_number,
        "passed": passed,
        "exit_code": process.returncode,
        "report_path": str(report_path),
        "log_path": str(log_path),
        "report": report
    }


def summarize_results(executions: list[dict]) -> dict:
    total_runs = len(executions)

    passed_runs = sum(
        execution["passed"]
        for execution in executions
    )

    valid_reports = [
        execution["report"]
        for execution in executions
        if execution["report"] is not None
    ]

    # Collect every scenario represented in the reports.
    scenario_names = sorted({
        scenario["name"]
        for report in valid_reports
        for scenario in report["scenarios"]
    })

    scenario_summaries = {}

    for name in scenario_names:
        scenario_results = []

        for report in valid_reports:
            matching_scenario = next(
                (
                    scenario
                    for scenario in report["scenarios"]
                    if scenario["name"] == name
                ),
                None
            )

            scenario_results.append(matching_scenario)

        scenario_passes = sum(
            scenario is not None
            and scenario["passed"] is True
            for scenario in scenario_results
        )

        # Discover the metric names for this scenario.
        metric_names = sorted({
            metric_name
            for scenario in scenario_results
            if scenario is not None
            for metric_name in scenario["metrics"]
        })

        metric_summaries = {}

        for metric_name in metric_names:
            metric_passes = sum(
                scenario is not None
                and scenario["metrics"].get(metric_name) is True
                for scenario in scenario_results
            )

            metric_summaries[metric_name] = {
                "passed": metric_passes,
                "total": len(valid_reports),
                "pass_rate": percentage(
                    metric_passes,
                    len(valid_reports)
                )
            }

        scenario_summaries[name] = {
            "passed": scenario_passes,
            "total": len(valid_reports),
            "pass_rate": percentage(
                scenario_passes,
                len(valid_reports)
            ),
            "metrics": metric_summaries
        }

    return {
        "total_runs": total_runs,
        "passed_runs": passed_runs,
        "overall_pass_rate": percentage(
            passed_runs,
            total_runs
        ),
        "valid_reports": len(valid_reports),
        "scenarios": scenario_summaries,
        "executions": [
            {
                "run": execution["run"],
                "passed": execution["passed"],
                "exit_code": execution["exit_code"],
                "report_path": execution["report_path"],
                "log_path": execution["log_path"]
            }
            for execution in executions
        ]
    }


def print_summary(summary: dict) -> None:
    print("\n=== RELIABILITY EVALUATION SUMMARY ===")

    print(
        f"Overall reliability: "
        f"{summary['overall_pass_rate']}% "
        f"({summary['passed_runs']}/{summary['total_runs']})"
    )

    print(
        f"Valid reports: "
        f"{summary['valid_reports']}/{summary['total_runs']}"
    )

    print("\n=== SCENARIO RELIABILITY ===")

    for name, scenario in summary["scenarios"].items():
        print(f"\nScenario: {name}")

        print(
            f"Pass rate: {scenario['pass_rate']}% "
            f"({scenario['passed']}/{scenario['total']})"
        )

        print("Metrics:")

        for metric_name, metric in scenario["metrics"].items():
            print(
                f"  {metric_name}: "
                f"{metric['pass_rate']}% "
                f"({metric['passed']}/{metric['total']})"
            )


def main():
    parser = argparse.ArgumentParser(
        description="Run repeated multi-turn agent evaluations."
    )

    parser.add_argument(
        "--runs",
        type=int,
        default=3,
        help="Number of evaluation repetitions (default: 3)."
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("evaluation-results/reliability"),
        help="Directory for evaluation reports and logs."
    )

    args = parser.parse_args()

    if args.runs < 1:
        parser.error("--runs must be at least 1")

    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    executions = []

    for run_number in range(1, args.runs + 1):
        print(
            f"\nExecuting evaluation "
            f"{run_number}/{args.runs}..."
        )

        execution = run_evaluation(
            run_number=run_number,
            output_dir=output_dir
        )

        executions.append(execution)

        status = "PASS" if execution["passed"] else "FAIL"

        print(f"Run {run_number}: {status}")

        if not execution["passed"]:
            print(f"Diagnostic log: {execution['log_path']}")

    summary = summarize_results(executions)

    summary_path = output_dir / "summary.json"

    summary_path.write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8"
    )

    print_summary(summary)

    print(f"\nSummary saved to: {summary_path}")

    # Suitable for future CI integration.
    if summary["passed_runs"] != summary["total_runs"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
