# Tool Calling

Tool calls are local and deterministic so the project runs without paid API keys.

## Tools

- `classify_ticket_tool`: keyword-scored synthetic classifier.
- `search_policy_tool`: local synthetic policy lookup.
- `check_risk_tool`: deterministic risk flag evaluation.
- `draft_response_tool`: policy-aware response drafting.

The tools are safe mock tools: they do not call external systems, mutate enterprise resources, grant access, send messages, or retrieve real records.

