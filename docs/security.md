# Security

This project is designed around safe local execution and synthetic data.

## Controls

- No paid API keys are required.
- No real enterprise systems are called.
- Audit logs exclude raw ticket descriptions.
- Suspected secrets trigger `SENSITIVE_DATA_RISK`.
- Unsupported privileged actions trigger human review.
- Synthetic policy files are bundled with the repository.

## Non-Goals

This version does not implement authentication, authorization, production persistence, real secret scanning, or real enterprise integrations.

