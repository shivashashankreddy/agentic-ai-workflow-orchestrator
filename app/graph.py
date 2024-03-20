"""LangGraph workflow assembly and execution."""

from typing import Any, TypedDict
from uuid import uuid4

from langgraph.graph import END, StateGraph

from app.agents import (
    human_review_preparation_agent,
    planner_agent,
    policy_validation_agent,
    response_drafting_agent,
    retrieval_context_agent,
    risk_review_agent,
    ticket_classification_agent,
)
from app.audit import write_audit_record
from app.schemas import (
    HumanReviewPacket,
    RiskFlag,
    TicketCategory,
    TicketRequest,
    WorkflowRunResponse,
    WorkflowState,
    WorkflowStatus,
)


class WorkflowGraphState(TypedDict, total=False):
    workflow_id: str
    ticket: dict[str, Any]
    plan: list[str]
    category: TicketCategory
    confidence: float
    policy_context: str
    policy_sources: list[str]
    policy_valid: bool
    draft_response: str
    risk_flags: list[RiskFlag]
    human_review: HumanReviewPacket | dict[str, Any] | None
    final_response: str
    status: WorkflowStatus
    agents_executed: list[str]
    tools_called: list[str]
    metadata: dict[str, Any]


def _node(fn):
    def invoke(state_dict: dict) -> dict:
        state = WorkflowState.model_validate(state_dict)
        return fn(state).model_dump(mode="python")

    return invoke


def build_workflow_graph():
    graph = StateGraph(WorkflowGraphState)
    graph.add_node("planner", _node(planner_agent))
    graph.add_node("classifier", _node(ticket_classification_agent))
    graph.add_node("retrieval", _node(retrieval_context_agent))
    graph.add_node("policy_validation", _node(policy_validation_agent))
    graph.add_node("response_drafting", _node(response_drafting_agent))
    graph.add_node("risk_review", _node(risk_review_agent))
    graph.add_node("prepare_human_review", _node(human_review_preparation_agent))

    graph.set_entry_point("planner")
    graph.add_edge("planner", "classifier")
    graph.add_edge("classifier", "retrieval")
    graph.add_edge("retrieval", "policy_validation")
    graph.add_edge("policy_validation", "response_drafting")
    graph.add_edge("response_drafting", "risk_review")
    graph.add_edge("risk_review", "prepare_human_review")
    graph.add_edge("prepare_human_review", END)
    return graph.compile()


def run_workflow(ticket: TicketRequest) -> WorkflowRunResponse:
    initial_state = WorkflowState(workflow_id=str(uuid4()), ticket=ticket)
    final_state = WorkflowState.model_validate(
        build_workflow_graph().invoke(initial_state.model_dump(mode="python"))
    )
    write_audit_record(final_state)
    return WorkflowRunResponse(
        workflow_id=final_state.workflow_id,
        status=final_state.status,
        category=final_state.category,
        confidence=final_state.confidence,
        risk_flags=final_state.risk_flags,
        final_response=final_state.final_response,
        human_review=final_state.human_review,
        agents_executed=final_state.agents_executed,
        tools_called=final_state.tools_called,
    )
