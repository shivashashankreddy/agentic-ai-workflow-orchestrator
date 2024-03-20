from app.schemas import RiskFlag, WorkflowStatus


def test_workflow_execution_routes_and_flags_access_request(client, access_ticket_payload):
    response = client.post("/workflow/run", json=access_ticket_payload)

    assert response.status_code == 200
    body = response.json()
    assert body["category"] == "ACCESS_REQUEST"
    assert body["status"] == WorkflowStatus.NEEDS_HUMAN_REVIEW
    assert RiskFlag.UNSUPPORTED_ACTION in body["risk_flags"]
    assert body["human_review"]["required"] is True
    assert "ticket_classification_agent" in body["agents_executed"]
    assert "check_risk_tool" in body["tools_called"]

