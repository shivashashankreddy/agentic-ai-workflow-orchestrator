"""JSONL audit logging without sensitive request payloads."""

import json
from datetime import UTC, datetime
from pathlib import Path

from app.config import get_settings
from app.schemas import AuditRecord, WorkflowState


def _audit_path() -> Path:
    settings = get_settings()
    settings.audit_log_dir.mkdir(parents=True, exist_ok=True)
    return settings.audit_log_dir / "workflow-audit.jsonl"


def write_audit_record(state: WorkflowState) -> AuditRecord:
    record = AuditRecord(
        workflow_id=state.workflow_id,
        timestamp=datetime.now(UTC).isoformat(),
        request_type=state.category.value,
        agents_executed=state.agents_executed,
        tools_called=state.tools_called,
        risk_flags=[flag.value for flag in state.risk_flags],
        final_status=state.status.value,
    )
    with _audit_path().open("a", encoding="utf-8") as handle:
        handle.write(record.model_dump_json() + "\n")
    return record


def read_audit_records(limit: int = 50) -> list[AuditRecord]:
    path = _audit_path()
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    records = [AuditRecord.model_validate(json.loads(line)) for line in lines if line.strip()]
    return records[-limit:]

