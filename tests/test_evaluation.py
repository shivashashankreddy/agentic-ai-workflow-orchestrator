from pathlib import Path


def test_evaluation_run_endpoint(client):
    response = client.post("/evaluation/run")

    assert response.status_code == 200
    body = response.json()
    assert body["total_cases"] == 4
    assert body["classification_accuracy"] >= 0.75
    assert body["human_review_accuracy"] >= 0.75
    assert Path(body["output_path"]).exists()

