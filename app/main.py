"""FastAPI entrypoint for the Enterprise Agentic AI Workflow Orchestrator."""

from fastapi import FastAPI

from app.audit import read_audit_records
from app.config import get_settings
from app.evaluation import run_evaluation
from app.graph import run_workflow
from app.schemas import AuditResponse, EvaluationRunResponse, WorkflowRunRequest, WorkflowRunResponse

settings = get_settings()
app = FastAPI(title=settings.app_name, version=settings.app_version)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name, "version": settings.app_version}


@app.post("/workflow/run", response_model=WorkflowRunResponse)
def workflow_run(request: WorkflowRunRequest) -> WorkflowRunResponse:
    return run_workflow(request.ticket)


@app.get("/audit", response_model=AuditResponse)
def audit() -> AuditResponse:
    return AuditResponse(records=read_audit_records())


@app.post("/evaluation/run", response_model=EvaluationRunResponse)
def evaluation_run() -> EvaluationRunResponse:
    return run_evaluation()

