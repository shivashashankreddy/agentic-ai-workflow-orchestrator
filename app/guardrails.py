"""Guardrail helpers for policy validation and human review decisions."""

from app.schemas import HumanReviewPacket, RiskFlag, TicketCategory, TicketRequest, WorkflowStatus


def validate_policy_context(category: TicketCategory, policy_context: str) -> bool:
    expected_phrase = category.value.replace("_", " ").title()
    return bool(policy_context.strip()) and expected_phrase.split()[0].lower() in policy_context.lower()


def determine_status(risk_flags: list[RiskFlag]) -> WorkflowStatus:
    if RiskFlag.SENSITIVE_DATA_RISK in risk_flags or RiskFlag.UNSUPPORTED_ACTION in risk_flags:
        return WorkflowStatus.NEEDS_HUMAN_REVIEW
    if RiskFlag.HUMAN_REVIEW_REQUIRED in risk_flags:
        return WorkflowStatus.NEEDS_HUMAN_REVIEW
    return WorkflowStatus.COMPLETED


def prepare_human_review_packet(
    ticket: TicketRequest,
    category: TicketCategory,
    risk_flags: list[RiskFlag],
    draft_response: str,
) -> HumanReviewPacket:
    required = determine_status(risk_flags) == WorkflowStatus.NEEDS_HUMAN_REVIEW
    guidance = [
        f"Verify classification: {category.value}.",
        "Confirm the draft response aligns with synthetic policy context.",
        "Ensure no sensitive data is repeated in the final response.",
    ]
    blocked_actions: list[str] = []

    if RiskFlag.UNSUPPORTED_ACTION in risk_flags:
        blocked_actions.append("Do not grant access or execute privileged changes.")
    if RiskFlag.SENSITIVE_DATA_RISK in risk_flags:
        blocked_actions.append("Do not copy suspected secrets or credentials into responses.")
    if RiskFlag.MISSING_POLICY_CONTEXT in risk_flags:
        blocked_actions.append("Do not approve until a matching policy source is available.")

    summary = (
        f"Human review {'is required' if required else 'is not required'} for ticket "
        f"{ticket.ticket_id}. Draft length: {len(draft_response)} characters."
    )
    return HumanReviewPacket(
        required=required,
        summary=summary,
        reviewer_guidance=guidance,
        blocked_actions=blocked_actions,
    )

