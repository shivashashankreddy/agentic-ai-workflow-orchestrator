"""Specialized local agents that wrap safe deterministic tools."""

from app.guardrails import determine_status, prepare_human_review_packet, validate_policy_context
from app.schemas import WorkflowState
from app.tools import classify_ticket_tool, check_risk_tool, draft_response_tool, search_policy_tool


def _record_agent(state: WorkflowState, agent_name: str) -> None:
    state.agents_executed.append(agent_name)


def planner_agent(state: WorkflowState) -> WorkflowState:
    _record_agent(state, "planner_agent")
    state.plan = [
        "classify_ticket",
        "retrieve_policy_context",
        "validate_policy",
        "draft_response",
        "review_risk",
        "prepare_human_review",
    ]
    return state


def ticket_classification_agent(state: WorkflowState) -> WorkflowState:
    _record_agent(state, "ticket_classification_agent")
    state.tools_called.append("classify_ticket_tool")
    result = classify_ticket_tool(state.ticket)
    state.category = result["category"]
    state.confidence = result["confidence"]
    state.metadata["classification_scores"] = {
        key.value: value for key, value in result["scores"].items()
    }
    return state


def retrieval_context_agent(state: WorkflowState) -> WorkflowState:
    _record_agent(state, "retrieval_context_agent")
    state.tools_called.append("search_policy_tool")
    result = search_policy_tool(state.category)
    state.policy_context = result["context"]
    state.policy_sources = result["sources"]
    return state


def policy_validation_agent(state: WorkflowState) -> WorkflowState:
    _record_agent(state, "policy_validation_agent")
    state.policy_valid = validate_policy_context(state.category, state.policy_context)
    return state


def response_drafting_agent(state: WorkflowState) -> WorkflowState:
    _record_agent(state, "response_drafting_agent")
    state.tools_called.append("draft_response_tool")
    state.draft_response = draft_response_tool(
        ticket=state.ticket,
        category=state.category,
        policy_context=state.policy_context,
        risk_flags=state.risk_flags,
    )
    return state


def risk_review_agent(state: WorkflowState) -> WorkflowState:
    _record_agent(state, "risk_review_agent")
    state.tools_called.append("check_risk_tool")
    state.risk_flags = check_risk_tool(
        ticket=state.ticket,
        category=state.category,
        policy_context=state.policy_context,
        confidence=state.confidence,
    )
    if not state.policy_valid and state.policy_context:
        from app.schemas import RiskFlag

        state.risk_flags = list(dict.fromkeys([*state.risk_flags, RiskFlag.POLICY_AMBIGUITY]))
    state.status = determine_status(state.risk_flags)
    return state


def human_review_preparation_agent(state: WorkflowState) -> WorkflowState:
    _record_agent(state, "human_review_preparation_agent")
    state.human_review = prepare_human_review_packet(
        ticket=state.ticket,
        category=state.category,
        risk_flags=state.risk_flags,
        draft_response=state.draft_response,
    )
    state.final_response = state.draft_response
    state.status = determine_status(state.risk_flags)
    return state

