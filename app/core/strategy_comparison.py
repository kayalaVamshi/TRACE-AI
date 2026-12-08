
import random
from typing import Any
from time import perf_counter
from app.core.runner import run_suite
from app.core.adaptive_selector import select_adaptive_scenarios

def compare_scenario_selections(
    scenarios: list[dict[str, Any]],
    historical_reports: list[dict[str, Any]],
    budget: int,
    random_seed: int = 42,
) -> dict[str, Any]:
    """
    Compare scenario selection across three strategies.

    All strategies use the same scenarios and test budget.
    Random selection is reproducible using a fixed seed.
    Historical reports are treated as a fixed snapshot.
    """

    if budget < 1:
        raise ValueError("Budget must be at least 1.")

    if budget > len(scenarios):
        raise ValueError(
            "Budget cannot exceed the number of available scenarios."
        )

    # Strategy 1: Static selection
    static_selected = scenarios[:budget]

    # Strategy 2: Random selection
    rng = random.Random(random_seed)
    random_selected = rng.sample(scenarios, budget)

    # Strategy 3: Adaptive selection
    adaptive_results = select_adaptive_scenarios(
        scenarios=scenarios,
        historical_reports=historical_reports,
        budget=budget,
    )

    adaptive_selected = [
        item["scenario"] for item in adaptive_results
    ]

    # Identify scenarios that historically failed.
    historical_failures = set()

    for report in historical_reports:
        for result in report.get("results", []):
            if not result.get("passed", False):
                scenario_id = result.get("scenario_id")

                if scenario_id:
                    historical_failures.add(scenario_id)

    def build_strategy_result(selected, strategy_name):
        selected_ids = [
            scenario["id"] for scenario in selected
        ]

        known_failures_selected = [
            scenario_id
            for scenario_id in selected_ids
            if scenario_id in historical_failures
        ]

        return {
            "strategy": strategy_name,
            "selected_scenarios": selected_ids,
            "scenarios_selected": len(selected_ids),
            "historically_failed_scenarios_selected": (
                known_failures_selected
            ),
            "historical_failure_coverage_percent": round(
                len(known_failures_selected)
                / len(historical_failures) * 100,
                2,
            ) if historical_failures else None,
        }

    return {
        "budget": budget,
        "random_seed": random_seed,
        "historical_reports_considered": len(historical_reports),
        "historically_failed_scenario_count": len(historical_failures),
        "comparison": [
            build_strategy_result(
                static_selected, "static"
            ),
            build_strategy_result(
                random_selected, "random"
            ),
            build_strategy_result(
                adaptive_selected, "adaptive"
            ),
        ],
        "important_note": (
            "This compares scenario selection strategies using "
            "a common historical snapshot. Historical failure "
            "coverage measures selection coverage, not actual "
            "failure detection accuracy."
        ),
    }


def run_strategy_experiments(
    scenarios: list[dict[str, Any]],
    historical_reports: list[dict[str, Any]],
    budget: int,
    random_seed: int = 42,
) -> dict[str, Any]:
    """
    Execute static, random and adaptive testing
    against the same deterministic mock agent.

    All strategies receive the same scenario budget
    and historical snapshot.
    """

    if budget < 1 or budget > len(scenarios):
        raise ValueError(
            "Budget must be between 1 and the number "
            "of available scenarios."
        )

    # Identify historically failed scenarios.
    historical_failures = {
        result["scenario_id"]
        for report in historical_reports
        for result in report.get("results", [])
        if result.get("scenario_id")
        and not result.get("passed", False)
    }

    # Static selection.
    static_selected = scenarios[:budget]

    # Random selection.
    rng = random.Random(random_seed)
    random_selected = rng.sample(scenarios, budget)

    # Adaptive selection.
    adaptive_results = select_adaptive_scenarios(
        scenarios=scenarios,
        historical_reports=historical_reports,
        budget=budget,
    )

    adaptive_selected = [
        item["scenario"] for item in adaptive_results
    ]

    strategies = [
        ("static", static_selected),
        ("random", random_selected),
        ("adaptive", adaptive_selected),
    ]

    experiment_results = []

    for strategy_name, selected_scenarios in strategies:
        start_time = perf_counter()

        execution = run_suite(
            scenarios=selected_scenarios
        )

        execution_time = perf_counter() - start_time

        actual_failures = {
            result["scenario_id"]
            for result in execution["results"]
            if not result["passed"]
        }

        detected_historical_failures = (
            actual_failures & historical_failures
        )

        experiment_results.append({
            "strategy": strategy_name,
            "selected_scenarios": [
                scenario["id"]
                for scenario in selected_scenarios
            ],
            "scenarios_executed": (
                execution["summary"]["scenarios_total"]
            ),
            "scenarios_passed": (
                execution["summary"]["scenarios_passed"]
            ),
            "scenarios_failed": (
                execution["summary"]["scenarios_failed"]
            ),
            "task_success_rate_percent": (
                execution["summary"]["task_success_rate_percent"]
            ),
            "actual_failed_scenarios": sorted(actual_failures),
            "historical_failures_detected": sorted(
                detected_historical_failures
            ),
            "historical_failure_detection_percent": round(
                len(detected_historical_failures)
                / len(historical_failures) * 100,
                2,
            ) if historical_failures else None,
            "execution_time_seconds": round(
                execution_time, 6
            ),
        })

    return {
        "experiment": "Static vs Random vs Adaptive",
        "agent": "deterministic_mock",
        "budget_per_strategy": budget,
        "random_seed": random_seed,
        "historical_reports_considered": len(historical_reports),
        "historically_failed_scenario_count": len(
            historical_failures
        ),
        "results": experiment_results,
        "important_note": (
            "All strategies were executed independently against "
            "the same deterministic mock agent and historical "
            "snapshot. Execution time is indicative and may vary. "
            "Results do not establish general superiority on "
            "real-world LLM agents."
        ),
    }
