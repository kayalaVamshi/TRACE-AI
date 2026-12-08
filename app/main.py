from datetime import datetime, timezone
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.core.runner import run_suite

app = FastAPI(
    title="TRACE-AI",
    description="Milestone 1: multi-turn AI-agent testing prototype",
    version="0.1.0",
)

# In-memory storage is intentional for Milestone 1.
# Reports disappear when the server restarts; persistence comes in a later milestone.
REPORTS: dict[str, dict] = {}


class RunRequest(BaseModel):
    agent_type: str = Field(default="mock_helpdesk", description="Milestone 1 supports mock_helpdesk")
    suite: str = Field(default="starter")


@app.get("/")
def root():
    return {
        "project": "TRACE-AI",
        "milestone": "1",
        "message": "AI-agent testing prototype is running",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}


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
            detail="Milestone 1 supports only agent_type='mock_helpdesk'.",
        )
    if request.suite != "starter":
        raise HTTPException(status_code=400, detail="Milestone 1 supports suite='starter'.")

    report = run_suite()
    report_id = str(uuid4())
    report["report_id"] = report_id
    report["created_at"] = datetime.now(timezone.utc).isoformat()
    REPORTS[report_id] = report
    return report


@app.get("/tests/{report_id}")
def get_report(report_id: str):
    report = REPORTS.get(report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found. Run a test first.")
    return report
