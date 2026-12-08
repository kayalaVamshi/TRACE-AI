
from app.core.adapter import AgentAdapter
from app.core.evaluator import evaluate_scenario
from app.core.mock_agent import MockHelpdeskAgent
from app.core.scenarios import STARTER_SCENARIOS


def run_suite(
    agent: AgentAdapter | None = None,
    scenarios: list[dict] | None = None,
) -> dict:
    """
    Execute selected scenarios using the common AgentAdapter interface.

    If no scenario list is supplied, execute the complete starter suite.
    """

    if agent is None:
        agent = MockHelpdeskAgent()

    scenarios_to_run = (
        scenarios if scenarios is not None else STARTER_SCENARIOS
    )

    scenario_results = []
    total_turns = 0

    for scenario in scenarios_to_run:
        agent.reset()

        if hasattr(agent, "set_scenario"):
            agent.set_scenario(scenario["id"])

        responses = []
        conversation = []

        for turn_number, user_message in enumerate(
            scenario["turns"], start=1
        ):
            agent_response = agent.send_message(user_message)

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

    passed = sum(
        1 for item in scenario_results if item["passed"]
    )

    failed = total - passed

    return {
        "agent": {
            "id": agent.agent_id,
            "name": agent.agent_name,
            "type": (
                "deterministic_mock"
                if isinstance(agent, MockHelpdeskAgent)
                else "custom_adapter"
            ),
        },
        "summary": {
            "scenarios_total": total,
            "scenarios_passed": passed,
            "scenarios_failed": failed,
            "task_success_rate_percent": (
                round((passed / total) * 100, 2)
                if total else 0
            ),
            "conversation_turns": total_turns,
        },
        "results": scenario_results,
        "important_note": (
            "This is a seeded prototype test using a deterministic mock agent "
            "and simple keyword checks. It validates the TRACE-AI pipeline, "
            "not real-world LLM reliability. Real agent adapters and stronger "
            "evaluation will be added in later milestones."
        ),
    }
