
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from app.core.runner import run_suite
from app.core.storage import (
    initialize_database,
    save_report,
    get_report as retrieve_report,
    list_reports,
)

app = FastAPI(
    title="TRACE-AI",
    description="Milestone 1.5: Persistent AI-agent testing prototype",
    version="0.2.0",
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


@app.get("/")
def root():
    return {
        "project": "TRACE-AI",
        "milestone": "1.5",
        "message": "AI-agent testing prototype is running",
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
