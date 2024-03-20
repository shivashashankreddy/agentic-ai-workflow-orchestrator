"""Typed request, response, and workflow state models."""

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class TicketCategory(str, Enum):
    AI_POLICY_REVIEW = "AI_POLICY_REVIEW"
    ACCESS_REQUEST = "ACCESS_REQUEST"
    FAILED_AUTOMATION = "FAILED_AUTOMATION"
    COMPLIANCE_ESCALATION = "COMPLIANCE_ESCALATION"
    UNKNOWN = "UNKNOWN"


class RiskFlag(str, Enum):
    LOW_CONFIDENCE = "LOW_CONFIDENCE"
    POLICY_AMBIGUITY = "POLICY_AMBIGUITY"
    HUMAN_REVIEW_REQUIRED = "HUMAN_REVIEW_REQUIRED"
    UNSUPPORTED_ACTION = "UNSUPPORTED_ACTION"
    SENSITIVE_DATA_RISK = "SENSITIVE_DATA_RISK"
    MISSING_POLICY_CONTEXT = "MISSING_POLICY_CONTEXT"


class WorkflowStatus(str, Enum):
    COMPLETED = "COMPLETED"
    NEEDS_HUMAN_REVIEW = "NEEDS_HUMAN_REVIEW"
    REJECTED = "REJECTED"


class TicketRequest(BaseModel):
    ticket_id: str = Field(..., examples=["SYN-ACCESS-001"])
    title: str
    description: str
    requester_role: str = "employee"
    urgency: str = "medium"


class WorkflowRunRequest(BaseModel):
    ticket: TicketRequest


class HumanReviewPacket(BaseModel):
    required: bool
    summary: str
    reviewer_guidance: list[str]
    blocked_actions: list[str] = Field(default_factory=list)


class WorkflowRunResponse(BaseModel):
    workflow_id: str
    status: WorkflowStatus
    category: TicketCategory
    confidence: float
    risk_flags: list[RiskFlag]
    final_response: str
    human_review: HumanReviewPacket
    agents_executed: list[str]
    tools_called: list[str]


class AuditRecord(BaseModel):
    workflow_id: str
    timestamp: str
    request_type: str
    agents_executed: list[str]
    tools_called: list[str]
    risk_flags: list[str]
    final_status: str


class AuditResponse(BaseModel):
    records: list[AuditRecord]


class EvaluationCase(BaseModel):
    name: str
    ticket: TicketRequest
    expected_category: TicketCategory
    expected_risk_flags: list[RiskFlag] = Field(default_factory=list)
    expected_human_review_required: bool


class EvaluationResult(BaseModel):
    case_name: str
    passed: bool
    category_match: bool
    missing_expected_flags: list[str]
    unexpected_flags: list[str]
    human_review_match: bool


class EvaluationRunResponse(BaseModel):
    evaluation_id: str
    timestamp: str
    total_cases: int
    passed_cases: int
    classification_accuracy: float
    human_review_accuracy: float
    results: list[EvaluationResult]
    output_path: str


class WorkflowState(BaseModel):
    workflow_id: str
    ticket: TicketRequest
    plan: list[str] = Field(default_factory=list)
    category: TicketCategory = TicketCategory.UNKNOWN
    confidence: float = 0.0
    policy_context: str = ""
    policy_sources: list[str] = Field(default_factory=list)
    policy_valid: bool = False
    draft_response: str = ""
    risk_flags: list[RiskFlag] = Field(default_factory=list)
    human_review: HumanReviewPacket | None = None
    final_response: str = ""
    status: WorkflowStatus = WorkflowStatus.COMPLETED
    agents_executed: list[str] = Field(default_factory=list)
    tools_called: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)

