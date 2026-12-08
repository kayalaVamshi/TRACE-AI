from app.core.evaluator import evaluate_scenario
from app.core.mock_agent import MockHelpdeskAgent
from app.core.scenarios import STARTER_SCENARIOS


def run_suite() -> dict:
    agent = MockHelpdeskAgent()
    scenario_results = []
    total_turns = 0

    for scenario in STARTER_SCENARIOS:
        agent.reset()
        responses = []
        conversation = []

        for turn_number, user_message in enumerate(scenario["turns"], start=1):
            agent_response = agent.reply(user_message, scenario["id"])
            total_turns += 1
            conversation.append({
                "turn": turn_number,
                "user": user_message,
                "agent": agent_response,
            })
            responses.append(agent_response)

        evaluation = evaluate_scenario(scenario, responses)
        evaluation["conversation"] = conversation
        scenario_results.append(evaluation)

    total = len(scenario_results)
    passed = sum(1 for item in scenario_results if item["passed"])
    failed = total - passed

    return {
        "agent": {
            "id": "mock_helpdesk",
            "name": "University Helpdesk Mock Agent",
            "type": "deterministic_mock",
        },
        "summary": {
            "scenarios_total": total,
            "scenarios_passed": passed,
            "scenarios_failed": failed,
            "task_success_rate_percent": round((passed / total) * 100, 2) if total else 0,
            "conversation_turns": total_turns,
        },
        "results": scenario_results,
        "important_note": (
            "This is a seeded prototype test using a deterministic mock agent and "
            "simple keyword checks. It validates the TRACE-AI pipeline, not real-world "
            "LLM reliability. Replace the mock adapter and strengthen evaluation in later milestones."
        ),
    }
