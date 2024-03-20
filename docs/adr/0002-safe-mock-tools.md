# ADR 0002: Safe Mock Tools

## Status

Accepted

## Context

Enterprise agentic systems often call tools. Portfolio code should demonstrate the pattern without creating unsafe fake integrations.

## Decision

Implement local safe mock tools that classify tickets, retrieve bundled policy documents, check risk, and draft responses.

## Consequences

The system shows tool-calling design without pretending to grant access, change systems, or connect to external services.

