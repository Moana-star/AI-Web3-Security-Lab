# Security notes and threat model

This document records the assumptions behind the demonstrations. It is not a security audit.

## API service

| Threat | Demonstrated control | Remaining work |
|---|---|---|
| Unauthenticated access | API-key dependency on protected route | Replace demo key with OAuth/OIDC or managed identity |
| Guessable key comparison | Constant-time comparison | Rotation, scoped credentials, monitoring |
| Malformed input | Pydantic schema and length/character constraints | Domain-specific validation and abuse testing |
| Accidental secret commit | Git ignore rules and environment example | Secret scanning in CI and secret manager |

The demo key is local only. Change it before any shared environment and do not expose the development server publicly.

## Agent workflow

Tool output is untrusted. The sample validates the requested asset, checks the returned value, catches expected failures, and avoids presenting a tool result as verified financial information.

A production agent would additionally need explicit tool allowlists, per-tool authorization, strict request and response schemas, timeouts, bounded retries, rate limits, prompt-injection-resistant handling of retrieved content, audit logs, user confirmation for consequential actions, and cost limits.

## Smart contract

The vault uses OpenZeppelin ownership, rejects invalid recipients and zero-value withdrawals, checks available balance, and emits events. Tests cover access control, deposits, withdrawal, and invalid recipient handling.

This is not a complete audit. Before real deployment, review compiler and dependency versions, threat model, access-control recovery, gas behavior, reentrancy properties, and independent audit findings. Never test with funds you cannot afford to lose.
