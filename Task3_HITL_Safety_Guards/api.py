
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .main import (
    run_agent,
    list_pending_actions,
    approve_pending_action,
    reject_pending_action,
    initialize_db
)

app = FastAPI(
    title="Week 6 Human Approval API",
    description="Human-in-the-loop refund approval demonstration"
)

initialize_db()


class AgentRequest(BaseModel):
    user_id: str
    request: str


@app.get("/")
def home():
    return {
        "application": "Week 6 HITL Safety API",
        "status": "running",
        "endpoints": [
            "POST /agent/run",
            "GET /pending-actions",
            "POST /pending-actions/{id}/approve",
            "POST /pending-actions/{id}/reject"
        ]
    }


@app.post("/agent/run")
def agent_run(payload: AgentRequest):
    result = run_agent(
        payload.user_id,
        payload.request
    )

    if result.get("http_status") == 429:
        raise HTTPException(
            status_code=429,
            detail=result["message"]
        )

    return result


@app.get("/pending-actions")
def get_pending_actions():
    return list_pending_actions()


@app.post("/pending-actions/{action_id}/approve")
def approve_action(action_id: int):
    result = approve_pending_action(action_id)

    if result["status"] in ["NOT_FOUND", "BLOCKED"]:
        raise HTTPException(
            status_code=404,
            detail=result
        )

    return result


@app.post("/pending-actions/{action_id}/reject")
def reject_action(action_id: int):
    result = reject_pending_action(action_id)

    if result["status"] == "NOT_FOUND":
        raise HTTPException(
            status_code=404,
            detail=result
        )

    return result