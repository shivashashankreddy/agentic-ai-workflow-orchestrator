"""Lightweight local evaluation over synthetic cases."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from app.config import get_settings
from app.graph import run_workflow
from app.sample_data import SYNTHETIC_EVALUATION_CASES
from app.schemas import EvaluationResult, EvaluationRunResponse


def run_evaluation() -> EvaluationRunResponse:
    evaluation_id = str(uuid4())
    timestamp = datetime.now(UTC).isoformat()
    results: list[EvaluationResult] = []
    classification_matches = 0
    human_review_matches = 0

    for case in SYNTHETIC_EVALUATION_CASES:
        response = run_workflow(case.ticket)
        actual_flags = {flag.value for flag in response.risk_flags}
        expected_flags = {flag.value for flag in case.expected_risk_flags}
        missing_flags = sorted(expected_flags - actual_flags)
        unexpected_flags = sorted(actual_flags - expected_flags)
        category_match = response.category == case.expected_category
        human_review_match = response.human_review.required == case.expected_human_review_required
        passed = category_match and not missing_flags and human_review_match
        classification_matches += int(category_match)
        human_review_matches += int(human_review_match)
        results.append(
            EvaluationResult(
                case_name=case.name,
                passed=passed,
                category_match=category_match,
                missing_expected_flags=missing_flags,
                unexpected_flags=unexpected_flags,
                human_review_match=human_review_match,
            )
        )

    settings = get_settings()
    settings.evaluation_results_dir.mkdir(parents=True, exist_ok=True)
    output_path = settings.evaluation_results_dir / f"evaluation-{evaluation_id}.json"
    response = EvaluationRunResponse(
        evaluation_id=evaluation_id,
        timestamp=timestamp,
        total_cases=len(results),
        passed_cases=sum(1 for result in results if result.passed),
        classification_accuracy=classification_matches / len(results),
        human_review_accuracy=human_review_matches / len(results),
        results=results,
        output_path=str(output_path),
    )
    output_path.write_text(
        json.dumps(response.model_dump(mode="json"), indent=2),
        encoding="utf-8",
    )
    return response

