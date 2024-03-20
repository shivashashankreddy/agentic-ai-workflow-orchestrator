# ADR 0003: Human-in-the-Loop Review

## Status

Accepted

## Context

Enterprise GenAI workflows need review gates when actions affect policy, compliance, or privileged access.

## Decision

Represent human review as an explicit workflow output with required status, reviewer guidance, and blocked actions.

## Consequences

The assistant prepares decisions and escalations instead of approving risky work autonomously.

