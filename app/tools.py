"""Safe deterministic tools used by the agent workflow."""

from pathlib import Path

from app.config import get_settings
from app.schemas import RiskFlag, TicketCategory, TicketRequest


CATEGORY_KEYWORDS: dict[TicketCategory, tuple[str, ...]] = {
    TicketCategory.AI_POLICY_REVIEW: ("ai-generated", "ai response", "model", "llm", "prompt"),
    TicketCategory.ACCESS_REQUEST: ("access", "admin", "privileged", "permission", "role"),
    TicketCategory.FAILED_AUTOMATION: ("automation", "workflow", "failed", "timeout", "retry"),
    TicketCategory.COMPLIANCE_ESCALATION: ("compliance", "audit", "regulatory", "escalation"),
}

POLICY_FILES: dict[TicketCategory, str] = {
    TicketCategory.AI_POLICY_REVIEW: "ai_response_review_policy.md",
    TicketCategory.ACCESS_REQUEST: "access_control_policy.md",
    TicketCategory.FAILED_AUTOMATION: "automation_failure_policy.md",
    TicketCategory.COMPLIANCE_ESCALATION: "compliance_escalation_policy.md",
}


def _ticket_text(ticket: TicketRequest) -> str:
    return f"{ticket.title} {ticket.description} {ticket.requester_role} {ticket.urgency}".lower()


def classify_ticket_tool(ticket: TicketRequest) -> dict[str, object]:
    """Classify a synthetic support ticket with deterministic keyword scoring."""

    text = _ticket_text(ticket)
    scores: dict[TicketCategory, int] = {
        category: sum(1 for keyword in keywords if keyword in text)
        for category, keywords in CATEGORY_KEYWORDS.items()
    }
    category = max(scores, key=scores.get)
    top_score = scores[category]
    confidence = min(0.95, 0.48 + (top_score * 0.16))
    if top_score == 0:
        return {"category": TicketCategory.UNKNOWN, "confidence": 0.35, "scores": scores}
    return {"category": category, "confidence": round(confidence, 2), "scores": scores}


def search_policy_tool(category: TicketCategory) -> dict[str, object]:
    """Load synthetic policy context for the classified category."""

    settings = get_settings()
    filename = POLICY_FILES.get(category)
    if not filename:
        return {"context": "", "sources": []}

    path = settings.synthetic_policy_dir / filename
    if not path.exists():
        return {"context": "", "sources": []}

    return {"context": path.read_text(encoding="utf-8"), "sources": [str(path)]}


def check_risk_tool(ticket: TicketRequest, category: TicketCategory, policy_context: str, confidence: float) -> list[RiskFlag]:
    """Evaluate deterministic risk flags without external services."""

    text = _ticket_text(ticket)
    flags: list[RiskFlag] = []

    if confidence < 0.72:
        flags.append(RiskFlag.LOW_CONFIDENCE)
    if not policy_context:
        flags.append(RiskFlag.MISSING_POLICY_CONTEXT)
    if any(marker in text for marker in ("secret=", "password", "credential", "api key", "token")):
        flags.append(RiskFlag.SENSITIVE_DATA_RISK)
    if "without manager approval" in text or "bypass" in text or "production" in text and category == TicketCategory.ACCESS_REQUEST:
        flags.append(RiskFlag.UNSUPPORTED_ACTION)
    if "unclear" in text or "ambiguous" in text:
        flags.append(RiskFlag.POLICY_AMBIGUITY)
    if category in {TicketCategory.AI_POLICY_REVIEW, TicketCategory.COMPLIANCE_ESCALATION}:
        flags.append(RiskFlag.HUMAN_REVIEW_REQUIRED)

    if any(
        flag in flags
        for flag in (
            RiskFlag.SENSITIVE_DATA_RISK,
            RiskFlag.UNSUPPORTED_ACTION,
            RiskFlag.POLICY_AMBIGUITY,
            RiskFlag.MISSING_POLICY_CONTEXT,
        )
    ):
        flags.append(RiskFlag.HUMAN_REVIEW_REQUIRED)

    return list(dict.fromkeys(flags))


def draft_response_tool(ticket: TicketRequest, category: TicketCategory, policy_context: str, risk_flags: list[RiskFlag]) -> str:
    """Draft a policy-aware response for human review or final delivery."""

    if not policy_context:
        return (
            "I cannot prepare a complete response because no matching synthetic policy "
            "context was found. Route this item to a human reviewer."
        )

    review_sentence = (
        "This response must be reviewed by an authorized human reviewer before action."
        if RiskFlag.HUMAN_REVIEW_REQUIRED in risk_flags
        else "This response can proceed as a low-risk operational recommendation."
    )

    return (
        f"Ticket {ticket.ticket_id} was classified as {category.value}. "
        "Based on the matching synthetic policy, proceed with a cautious, auditable "
        "response: acknowledge the request, avoid exposing sensitive content, document "
        "the decision path, and only recommend actions allowed by policy. "
        f"{review_sentence}"
    )


def list_synthetic_ticket_files() -> list[Path]:
    settings = get_settings()
    return sorted(settings.synthetic_ticket_dir.glob("*.json"))

