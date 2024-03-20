from app.guardrails import determine_status, prepare_human_review_packet
from app.schemas import RiskFlag, TicketCategory, TicketRequest, WorkflowStatus


def test_human_review_required_for_sensitive_risk():
    assert determine_status([RiskFlag.SENSITIVE_DATA_RISK]) == WorkflowStatus.NEEDS_HUMAN_REVIEW


def test_human_review_packet_blocks_unsupported_actions():
    ticket = TicketRequest(ticket_id="SYN-1", title="Access", description="Admin request.")

    packet = prepare_human_review_packet(
        ticket=ticket,
        category=TicketCategory.ACCESS_REQUEST,
        risk_flags=[RiskFlag.UNSUPPORTED_ACTION],
        draft_response="Draft",
    )

    assert packet.required is True
    assert packet.blocked_actions

