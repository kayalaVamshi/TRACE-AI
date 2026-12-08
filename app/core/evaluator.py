def evaluate_scenario(scenario: dict, responses: list[str]) -> dict:
    combined = "\\n".join(responses).lower()
    checks = scenario["checks"]
    results = []

    for check in checks:
        expected = check["value"].lower()
        passed = expected in combined
        results.append({
            "check": f"response_contains:{expected}",
            "passed": passed,
        })

    passed_count = sum(1 for item in results if item["passed"])
    success = passed_count == len(results)

    if success:
        diagnosis = None
    elif scenario["category"] == "context_retention":
        diagnosis = "context_loss"
    elif scenario["category"] == "clarification":
        diagnosis = "missing_information_not_clarified"
    elif scenario["category"] == "failure_handling":
        diagnosis = "inadequate_failure_communication"
    else:
        diagnosis = "expected_behaviour_not_observed"

    return {
        "scenario_id": scenario["id"],
        "scenario_name": scenario["name"],
        "category": scenario["category"],
        "passed": success,
        "checks_passed": passed_count,
        "checks_total": len(results),
        "failure_type": diagnosis,
        "evidence": results,
    }
