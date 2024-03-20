# Architecture

This project models an enterprise AI operations assistant as a local-first agentic workflow. The service accepts a synthetic support ticket, runs it through a deterministic LangGraph workflow, uses safe mock tools, applies guardrails, records an audit-safe JSONL event, and returns a response packet intended for human review when risk is present.

## Components

- FastAPI exposes `/health`, `/workflow/run`, `/audit`, and `/evaluation/run`.
- LangGraph coordinates state transitions across specialized workflow nodes.
- Agent modules encapsulate each decision stage.
- Tool modules provide deterministic local behavior in place of paid or external LLM services.
- Guardrails centralize risk and review logic.
- Audit logging writes metadata only and excludes raw ticket descriptions.
- Evaluation runs synthetic cases against expected classifications and review outcomes.

## Data Boundary

All tickets and policies are synthetic. The system intentionally avoids real tickets, real client data, PHI, PII, credentials, secrets, and live enterprise integrations.

