# Architecture

## Current application boundary

The first integrated workflow uses one Django application and a React client. Django owns validation, authorization, classification and persistence. The browser is a presentation client; it does not decide event severity.

```text
Analyst -> React + TypeScript dashboard
       -> HTTPS / JSON + X-Lab-API-Key
       -> Django REST Framework
          |-- API-key permission (development gate)
          |-- serializer validation
          |-- deterministic Python rules
          |-- SecurityEvent model
       -> SQLite (local) / PostgreSQL (configured)
```

## Request lifecycle

1. `POST /api/v1/events/` receives a target identifier, event type and optional context.
2. The permission class compares the supplied key with the configured server-side value using constant-time comparison. If no key is configured, access is denied.
3. The serializer validates fields and rejects URL/path input; no target interaction occurs.
4. `analyze_event` applies a documented deterministic rule and returns severity plus explanation.
5. The event and explanation are persisted and returned as a serialized record.

## Design decisions

- **Monolith first:** one deployable Django service keeps the initial system understandable and inexpensive to operate.
- **Server-side classification:** severity is assigned in Python, not trusted from the client.
- **Explicit rules:** early results are reproducible and explainable; they are not described as AI predictions.
- **Local-first:** SQLite makes the first workflow easy to run; PostgreSQL can be configured through `DATABASE_URL`.
- **Separate capability boundaries:** AI workflows and smart-contract tooling remain separate modules until their interfaces and security controls are defined.

## Planned evolution

The AI module should consume normalized event records through a bounded service interface, return structured evidence-linked findings and require analyst review. The Web3 module should expose only explicitly selected contract operations, use local development chains first and never handle production wallet secrets in the dashboard.

## Analyst review and audit workflow

A key holder can change an event between `open` and `reviewed` using `POST /api/v1/events/{id}/review/`. The transition and its note are written in one database transaction. The event history is available at `GET /api/v1/events/{id}/history/`. Repeating the current status is idempotent and does not create a duplicate audit row.

The audit actor is deliberately recorded as `shared_api_key`. Because this development build has a shared credential and no individual user identity, the audit record does not claim to identify a specific analyst. Production attribution requires authenticated user identities and role-based authorization.
