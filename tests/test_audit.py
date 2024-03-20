from app.audit import read_audit_records


def test_audit_endpoint_excludes_ticket_description(client, access_ticket_payload):
    run_response = client.post("/workflow/run", json=access_ticket_payload)
    assert run_response.status_code == 200

    audit_response = client.get("/audit")
    body = audit_response.json()

    assert audit_response.status_code == 200
    assert len(body["records"]) == 1
    serialized = str(body["records"][0])
    assert "without manager approval" not in serialized
    assert body["records"][0]["workflow_id"] == run_response.json()["workflow_id"]


def test_read_audit_records_empty_before_runs():
    assert read_audit_records() == []

