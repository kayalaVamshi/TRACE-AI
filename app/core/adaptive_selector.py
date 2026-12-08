
from collections import defaultdict
from typing import Any


def select_adaptive_scenarios(
    scenarios: list[dict[str, Any]],
    historical_reports: list[dict[str, Any]],
    budget: int,
) -> list[dict[str, Any]]:
    """
    Select scenarios using historical testing results.

    Selection policy:
    1. Test previously untested scenarios first.
    2. Once all scenarios have been tested, prioritize
       scenarios with higher historical failure rates.
    3. Use failure count and attempt count as tie-breakers.

    This is a deterministic, explainable selection algorithm.
    """

    if budget <= 0:
        return []

    stats = defaultdict(
        lambda: {"attempts": 0, "failures": 0}
    )

    # Collect historical results for each scenario.
    for report in historical_reports:
        for result in report.get("results", []):
            scenario_id = result.get("scenario_id")

            if scenario_id is None:
                continue

            stats[scenario_id]["attempts"] += 1

            if not result.get("passed", False):
                stats[scenario_id]["failures"] += 1

    candidates = []

    for index, scenario in enumerate(scenarios):
        scenario_id = scenario["id"]

        attempts = stats[scenario_id]["attempts"]
        failures = stats[scenario_id]["failures"]

        failure_rate = (
            failures / attempts if attempts else 0.0
        )

        if attempts == 0:
            priority_group = 0
            reason = "Scenario has never been tested."
        elif failures > 0:
            priority_group = 1
            reason = (
                f"Previously failed {failures} time(s) "
                f"out of {attempts} attempt(s)."
            )
        else:
            priority_group = 2
            reason = (
                f"Previously passed all {attempts} "
                "attempt(s)."
            )

        candidates.append({
            "scenario": scenario,
            "scenario_id": scenario_id,
            "attempts": attempts,
            "failures": failures,
            "failure_rate": round(failure_rate, 4),
            "priority_group": priority_group,
            "reason": reason,
            "original_order": index,
        })

    # Lower priority_group is selected first.
    # Within failed scenarios, higher failure rate comes first.
    candidates.sort(
        key=lambda item: (
            item["priority_group"],
            -item["failure_rate"],
            -item["failures"],
            item["attempts"],
            item["original_order"],
        )
    )

    return candidates[:budget]
