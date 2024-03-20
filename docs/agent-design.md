# Agent Design

The workflow uses specialized agents instead of a single chatbot-style function. Each agent owns one enterprise workflow responsibility.

## Agents

- `planner_agent`: establishes the workflow plan.
- `ticket_classification_agent`: classifies the request using a deterministic tool.
- `retrieval_context_agent`: retrieves synthetic policy context.
- `policy_validation_agent`: checks whether policy context is available and relevant.
- `response_drafting_agent`: drafts a policy-aware response.
- `risk_review_agent`: applies risk flags and final status logic.
- `human_review_preparation_agent`: packages reviewer guidance and blocked actions.

This design makes the decision path inspectable, testable, and auditable.

