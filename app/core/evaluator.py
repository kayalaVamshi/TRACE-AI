
from typing import Any


def evaluate_scenario(
    scenario: dict,
    responses: list[str],
) -> dict:
    """
    Evaluate an agent's responses against scenario expectations.

    Current evaluation uses deterministic keyword checks.
    Each check produces evidence that can be inspected later.
    """

    checks = scenario.get("checks", [])
    combined = "\n".join(responses).casefold()

    evidence = []

    for check in checks:
        expected = str(check.get("value", "")).strip()

        if not expected:
            evidence.append({
                "check": "response_contains",
                "expected": expected,
                "passed": False,
                "reason": "Empty expected value",
            })
            continue

        passed = expected.casefold() in combined

        evidence.append({
            "check": "response_contains",
            "expected": expected,
            "passed": passed,
            "reason": (
                "Expected content found in agent response"
                if passed
                else "Expected content not found in agent response"
            ),
        })

    total_checks = len(evidence)
    passed_count = sum(
        1 for item in evidence if item["passed"]
    )

    success = total_checks > 0 and passed_count == total_checks

    diagnosis = diagnose_failure(
        scenario=scenario,
        evidence=evidence,
    )

    return {
        "scenario_id": scenario["id"],
        "scenario_name": scenario["name"],
        "category": scenario["category"],
        "passed": success,
        "checks_passed": passed_count,
        "checks_total": total_checks,
        "failure_type": diagnosis["failure_type"],
        "diagnosis": diagnosis,
        "evidence": evidence,
    }


def diagnose_failure(
    scenario: dict,
    evidence: list[dict[str, Any]],
) -> dict:
    """
    Produce a structured, evidence-linked failure diagnosis.

    This is a rule-based diagnosis, not an LLM-generated explanation.
    """

    failed_checks = [
        item for item in evidence if not item["passed"]
    ]

    if not failed_checks:
        return {
            "failure_type": None,
            "severity": "none",
            "explanation": "All expected checks passed.",
            "failed_checks": [],
            "suggested_action": None,
        }

    category = scenario.get("category", "")

    diagnosis_rules = {
        "context_retention": {
            "failure_type": "context_loss",
            "severity": "high",
            "explanation": (
                "The agent failed to demonstrate the expected "
                "information retention across the tested conversation."
            ),
            "suggested_action": (
                "Inspect conversation history handling and memory retrieval."
            ),
        },
        "clarification": {
            "failure_type": "missing_information_not_clarified",
            "severity": "medium",
            "explanation": (
                "The agent did not provide the expected clarification."
            ),
            "suggested_action": (
                "Improve missing-information detection and clarification prompts."
            ),
        },
        "failure_handling": {
            "failure_type": "inadequate_failure_communication",
            "severity": "high",
            "explanation": (
                "The agent did not communicate the expected service failure "
                "or recovery guidance."
            ),
            "suggested_action": (
                "Improve error communication and safe recovery instructions."
            ),
        },
        "changing_requirements": {
            "failure_type": "requirement_update_failure",
            "severity": "medium",
            "explanation": (
                "The agent did not demonstrate the expected handling "
                "of a changed requirement."
            ),
            "suggested_action": (
                "Check whether updated user instructions override "
                "previous requirements correctly."
            ),
        },
    }

    selected = diagnosis_rules.get(category)

    if selected is None:
        selected = {
            "failure_type": "expected_behaviour_not_observed",
            "severity": "medium",
            "explanation": (
                "One or more expected response conditions were not satisfied."
            ),
            "suggested_action": (
                "Inspect the failed checks and corresponding conversation."
            ),
        }

    return {
        **selected,
        "failed_checks": [
            item["expected"] for item in failed_checks
        ],
    }
