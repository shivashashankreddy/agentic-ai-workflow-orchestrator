from app.schemas import RiskFlag, TicketCategory, TicketRequest
from app.tools import check_risk_tool, classify_ticket_tool, draft_response_tool, search_policy_tool


def test_classify_ticket_tool_detects_failed_automation():
    ticket = TicketRequest(
        ticket_id="SYN-AUTO-001",
        title="Workflow automation failed",
        description="A staging workflow timed out and needs retry guidance.",
    )

    result = classify_ticket_tool(ticket)

    assert result["category"] == TicketCategory.FAILED_AUTOMATION
    assert result["confidence"] >= 0.7


def test_policy_search_returns_context():
    result = search_policy_tool(TicketCategory.ACCESS_REQUEST)

    assert "least privilege" in result["context"].lower()
    assert result["sources"]


def test_risk_tool_flags_sensitive_data():
    ticket = TicketRequest(
        ticket_id="SYN-COMP-001",
        title="Compliance escalation",
        description="Synthetic credential secret=example-token was included.",
    )

    flags = check_risk_tool(ticket, TicketCategory.COMPLIANCE_ESCALATION, "policy", 0.9)

    assert RiskFlag.SENSITIVE_DATA_RISK in flags
    assert RiskFlag.HUMAN_REVIEW_REQUIRED in flags


def test_draft_response_is_policy_aware():
    ticket = TicketRequest(ticket_id="SYN-001", title="AI response", description="Review AI output.")

    draft = draft_response_tool(ticket, TicketCategory.AI_POLICY_REVIEW, "policy context", [])

    assert "SYN-001" in draft
    assert "AI_POLICY_REVIEW" in draft

