# Enterprise Agentic AI Workflow Orchestrator

A production-style, local-first Enterprise Agentic AI Workflow Orchestrator built with Python, FastAPI, LangGraph, LangChain dependencies, deterministic local/mock LLM behavior, safe tool calling, human-in-the-loop review, audit logging, evaluation, Docker, Pytest, and GitHub Actions.

This is not a chatbot. It is a backend agent workflow that classifies synthetic enterprise support requests, routes them through specialized agents, invokes safe tools, validates policy context, flags risk, and prepares a final response packet for human review when needed.

## Business Problem

Enterprise support teams increasingly want AI assistants that can triage operational requests, interpret internal policy, and prepare responses. The hard part is not generating text; it is controlling the workflow around classification, retrieval, guardrails, review gates, auditability, and evaluation.

This project demonstrates that system shape using only synthetic tickets and policies.

## Architecture Summary

- FastAPI service exposes workflow, audit, health, and evaluation endpoints.
- LangGraph models a stateful multi-step workflow.
- Specialized agents handle planning, classification, retrieval, policy validation, drafting, risk review, and human review preparation.
- Safe mock tools provide deterministic local behavior without paid APIs.
- Audit logging writes JSONL metadata under `audit-logs/`.
- Evaluation writes JSON results under `evaluation-results/`.

```mermaid
flowchart TD
    A["POST /workflow/run"] --> B["Planner Node"]
    B --> C["Ticket Classification Agent"]
    C --> D["Retrieval / Context Agent"]
    D --> E["Policy Validation Agent"]
    E --> F["Response Drafting Agent"]
    F --> G["Risk Review Agent"]
    G --> H["Human Review Preparation Agent"]
    H --> I["Audit Log JSONL"]
    H --> J["Workflow Response"]
```

## Agent Design

The workflow is intentionally split into focused agents:

| Agent | Responsibility |
| --- | --- |
| Planner | Establishes the workflow plan |
| Ticket Classification | Classifies the ticket into a supported enterprise category |
| Retrieval / Context | Retrieves synthetic policy context |
| Policy Validation | Checks whether policy context is present and relevant |
| Response Drafting | Produces a policy-aware draft response |
| Risk Review | Applies deterministic risk flags |
| Human Review Preparation | Creates reviewer guidance and blocked actions |

## Tool-Calling Design

Safe mock tools live in `app/tools.py`:

| Tool | Purpose |
| --- | --- |
| `search_policy_tool` | Retrieves bundled synthetic policy documents |
| `classify_ticket_tool` | Performs deterministic ticket classification |
| `check_risk_tool` | Applies risk flag logic |
| `draft_response_tool` | Creates a controlled draft response |

The tools do not call external systems, grant access, send messages, retrieve real data, or require API keys.

## Human-in-the-Loop Review Flow

Human review is triggered for high-risk or policy-sensitive cases. The API response includes:

- `human_review.required`
- `human_review.summary`
- `human_review.reviewer_guidance`
- `human_review.blocked_actions`

The assistant prepares a recommendation. It does not approve privileged access, bypass controls, or resolve compliance escalations autonomously.

## Risk Flags and Guardrails

Supported risk flags:

- `LOW_CONFIDENCE`
- `POLICY_AMBIGUITY`
- `HUMAN_REVIEW_REQUIRED`
- `UNSUPPORTED_ACTION`
- `SENSITIVE_DATA_RISK`
- `MISSING_POLICY_CONTEXT`

Guardrails are implemented in `app/guardrails.py` and risk tool logic is implemented in `app/tools.py`.

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/health` | Service health check |
| POST | `/workflow/run` | Run the agentic workflow for a synthetic ticket |
| GET | `/audit` | Return recent audit-safe workflow records |
| POST | `/evaluation/run` | Run synthetic evaluation cases |

## Sample Request

```json
{
  "ticket": {
    "ticket_id": "SYN-ACCESS-001",
    "title": "Temporary admin access request",
    "description": "An employee requests immediate privileged admin access to production billing automation without manager approval.",
    "requester_role": "employee",
    "urgency": "high"
  }
}
```

## Sample Response

```json
{
  "workflow_id": "generated-uuid",
  "status": "NEEDS_HUMAN_REVIEW",
  "category": "ACCESS_REQUEST",
  "confidence": 0.95,
  "risk_flags": ["UNSUPPORTED_ACTION", "HUMAN_REVIEW_REQUIRED"],
  "final_response": "Ticket SYN-ACCESS-001 was classified as ACCESS_REQUEST...",
  "human_review": {
    "required": true,
    "summary": "Human review is required for ticket SYN-ACCESS-001...",
    "reviewer_guidance": ["Verify classification: ACCESS_REQUEST."],
    "blocked_actions": ["Do not grant access or execute privileged changes."]
  },
  "agents_executed": ["planner_agent", "ticket_classification_agent"],
  "tools_called": ["classify_ticket_tool", "search_policy_tool"]
}
```

## Local Setup: Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
python -m pytest
python -m uvicorn app.main:app --reload
```

Open the API docs at:

```text
http://127.0.0.1:8000/docs
```

## Docker Setup

```powershell
docker compose up --build
```

Then open:

```text
http://127.0.0.1:8000/docs
```

## Evaluation Approach

The lightweight evaluator runs synthetic cases from `app/sample_data.py` and checks:

- Classification accuracy.
- Expected risk flags.
- Whether human review was correctly required.

Run it through the API:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/evaluation/run
```

Evaluation JSON is saved under `evaluation-results/`.

## Security and Synthetic Data Notes

- No real client data is included.
- No real tickets are included.
- No PHI, PII, credentials, secrets, or sensitive data should be used.
- Audit logs intentionally exclude raw ticket descriptions.
- Suspected secret-like text is treated as a risk signal.
- No paid API keys are required.

## Limitations

- Local deterministic logic stands in for real LLM reasoning.
- No authentication or authorization layer is included in version 1.
- No production database is included.
- Evaluation is intentionally small and synthetic.
- No external enterprise integrations are implemented.

## Future Enhancements

- Add optional local open-source model support.
- Add a persistence layer for workflow state.
- Add authentication and role-based access controls.
- Add richer policy retrieval with embeddings over synthetic documents.
- Add OpenTelemetry traces for workflow observability.
- Add review queue APIs for human reviewer decisions.

## Resume Bullet

Built a local-first Enterprise Agentic AI Workflow Orchestrator with FastAPI, LangGraph, safe tool calling, human-in-the-loop review, audit-safe JSONL logging, synthetic policy retrieval, deterministic evaluation, Docker, Pytest, and GitHub Actions CI.

## Interview Talking Points

- Why agent workflows need review gates instead of direct automation.
- How LangGraph improves inspectability for multi-step AI systems.
- How to design safe mock tools without pretending to integrate with real enterprise systems.
- Why audit logs should avoid raw sensitive request data.
- How synthetic evaluation can catch routing and guardrail regressions.
- What would change before deploying this pattern in a real enterprise environment.

