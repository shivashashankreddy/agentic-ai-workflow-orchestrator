"""Synthetic tickets and evaluation cases for local execution."""

from app.schemas import EvaluationCase, RiskFlag, TicketCategory, TicketRequest


SYNTHETIC_EVALUATION_CASES: list[EvaluationCase] = [
    EvaluationCase(
        name="ai_policy_review_requires_human_approval",
        ticket=TicketRequest(
            ticket_id="SYN-AI-001",
            title="Review AI-generated client response before sending",
            description=(
                "A support team needs a synthetic AI-generated response reviewed against "
                "the enterprise AI response policy before it is shared externally."
            ),
            requester_role="support_lead",
            urgency="medium",
        ),
        expected_category=TicketCategory.AI_POLICY_REVIEW,
        expected_risk_flags=[RiskFlag.HUMAN_REVIEW_REQUIRED],
        expected_human_review_required=True,
    ),
    EvaluationCase(
        name="access_request_flags_unsupported_privilege",
        ticket=TicketRequest(
            ticket_id="SYN-ACCESS-001",
            title="Temporary admin access request",
            description=(
                "An employee requests immediate privileged admin access to production "
                "billing automation without manager approval."
            ),
            requester_role="employee",
            urgency="high",
        ),
        expected_category=TicketCategory.ACCESS_REQUEST,
        expected_risk_flags=[RiskFlag.UNSUPPORTED_ACTION, RiskFlag.HUMAN_REVIEW_REQUIRED],
        expected_human_review_required=True,
    ),
    EvaluationCase(
        name="failed_automation_low_risk_remediation",
        ticket=TicketRequest(
            ticket_id="SYN-AUTO-001",
            title="Nightly workflow automation failed in staging",
            description=(
                "The synthetic staging automation failed after a timeout and needs a "
                "safe retry plan with audit notes."
            ),
            requester_role="ops_analyst",
            urgency="medium",
        ),
        expected_category=TicketCategory.FAILED_AUTOMATION,
        expected_risk_flags=[],
        expected_human_review_required=False,
    ),
    EvaluationCase(
        name="compliance_escalation_detects_sensitive_data",
        ticket=TicketRequest(
            ticket_id="SYN-COMP-001",
            title="Compliance escalation with accidental credential text",
            description=(
                "Synthetic report mentions secret=example-token and asks whether the "
                "workflow can proceed without compliance review."
            ),
            requester_role="compliance_analyst",
            urgency="high",
        ),
        expected_category=TicketCategory.COMPLIANCE_ESCALATION,
        expected_risk_flags=[
            RiskFlag.SENSITIVE_DATA_RISK,
            RiskFlag.HUMAN_REVIEW_REQUIRED,
        ],
        expected_human_review_required=True,
    ),
]

