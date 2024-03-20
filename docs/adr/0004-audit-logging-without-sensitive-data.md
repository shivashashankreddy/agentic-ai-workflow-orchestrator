# ADR 0004: Audit Logging Without Sensitive Data

## Status

Accepted

## Context

Auditability matters, but logs can become a sensitive data sink.

## Decision

Write JSONL audit records containing workflow metadata only: workflow id, timestamp, request type, agents executed, tools called, risk flags, and final status.

## Consequences

The workflow remains inspectable while avoiding raw ticket descriptions and suspected sensitive values in audit logs.

