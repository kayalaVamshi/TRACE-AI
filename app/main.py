
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from app.core.runner import run_suite
from app.core.scenarios import STARTER_SCENARIOS
from app.core.adaptive_selector import select_adaptive_scenarios

from app.core.strategy_comparison import run_strategy_experiments

from app.core.storage import (
    initialize_database,
    save_report,
    get_report as retrieve_report,
    list_reports,
    get_historical_reports,
)

app = FastAPI(
    title="TRACE-AI",
    description="Milestone 1.6: Adaptive AI-agent testing prototype",
    version="0.3.0",
)


@app.on_event("startup")
def startup():
    initialize_database()


class RunRequest(BaseModel):
    agent_type: str = Field(
        default="mock_helpdesk",
        description="Currently supports mock_helpdesk",
    )
    suite: str = Field(default="starter")


class AdaptiveRunRequest(BaseModel):
    agent_type: str = Field(default="mock_helpdesk")
    suite: str = Field(default="starter")
    budget: int = Field(default=3, ge=1, le=5)

class CompareRunRequest(BaseModel):
    agent_type: str = Field(default="mock_helpdesk")
    suite: str = Field(default="starter")
    budget: int = Field(default=2, ge=1, le=5)
    random_seed: int = Field(default=42, ge=0)
@app.get("/")
def root():
    return {
        "project": "TRACE-AI",
        "milestone": "1.6",
        "message": "Adaptive AI-agent testing prototype is running",
        "storage": "SQLite",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/agents")
def list_agents():
    return {
        "agents": [
            {
                "id": "mock_helpdesk",
                "name": "University Helpdesk Mock Agent",
                "kind": "mock",
                "status": "ready",
                "note": "Deterministic demonstration agent; not an external LLM.",
            }
        ]
    }


@app.post("/tests/run")
def start_test(request: RunRequest):
    if request.agent_type != "mock_helpdesk":
        raise HTTPException(
            status_code=400,
            detail="Currently supports only agent_type='mock_helpdesk'.",
        )

    if request.suite != "starter":
        raise HTTPException(
            status_code=400,
            detail="Currently supports suite='starter'.",
        )

    report = run_suite()
    report["report_id"] = str(uuid4())
    report["created_at"] = datetime.now(timezone.utc).isoformat()
    report["testing_strategy"] = "static"

    save_report(report)

    return report


@app.post("/tests/adaptive")
def start_adaptive_test(request: AdaptiveRunRequest):
    if request.agent_type != "mock_helpdesk":
        raise HTTPException(
            status_code=400,
            detail="Currently supports only agent_type='mock_helpdesk'.",
        )

    if request.suite != "starter":
        raise HTTPException(
            status_code=400,
            detail="Currently supports suite='starter'.",
        )

    historical_reports = get_historical_reports()

    selected = select_adaptive_scenarios(
        scenarios=STARTER_SCENARIOS,
        historical_reports=historical_reports,
        budget=request.budget,
    )

    selected_scenarios = [
        item["scenario"] for item in selected
    ]

    report = run_suite(scenarios=selected_scenarios)

    report["report_id"] = str(uuid4())
    report["created_at"] = datetime.now(timezone.utc).isoformat()
    report["testing_strategy"] = "adaptive"
    report["adaptive_selection"] = {
        "budget": request.budget,
        "historical_reports_considered": len(historical_reports),
        "selected_scenarios": [
            {
                "scenario_id": item["scenario_id"],
                "reason": item["reason"],
                "historical_attempts": item["attempts"],
                "historical_failures": item["failures"],
                "historical_failure_rate": item["failure_rate"],
            }
            for item in selected
        ],
    }

    save_report(report)

    return report


@app.get("/tests")
def get_test_history(limit: int = Query(default=20, ge=1, le=100)):
    reports = list_reports(limit)

    return {
        "total": len(reports),
        "reports": reports,
    }


@app.get("/tests/{report_id}")
def get_report(report_id: str):
    report = retrieve_report(report_id)

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Report not found.",
        )

    return report


@app.post("/tests/compare")
def compare_test_strategies(request: CompareRunRequest):
    if request.agent_type != "mock_helpdesk":
        raise HTTPException(
            status_code=400,
            detail="Currently supports only agent_type='mock_helpdesk'.",
        )

    if request.suite != "starter":
        raise HTTPException(
            status_code=400,
            detail="Currently supports suite='starter'.",
        )

    if request.budget > len(STARTER_SCENARIOS):
        raise HTTPException(
            status_code=400,
            detail="Budget exceeds the available scenario count.",
        )

    # Freeze historical data for a fair comparison.
    historical_reports = get_historical_reports()

    result = run_strategy_experiments(
        scenarios=STARTER_SCENARIOS,
        historical_reports=historical_reports,
        budget=request.budget,
        random_seed=request.random_seed,
    )

    result["experiment_id"] = str(uuid4())
    result["created_at"] = datetime.now(timezone.utc).isoformat()

    return result
