# Security notes and threat boundaries

## Assets

- Security-event records and analyst context
- API access key during local development
- Django signing secret and database credentials
- Future smart-contract deployment keys and wallet material

## Current controls

| Threat | Current control | Limitation |
|---|---|---|
| Unauthorized event API access | Required server-side API key; constant-time comparison; fail-closed when unset | Shared development key, not user identity or per-user authorization |
| Malformed input | DRF serializer validation, field limits and hostname/identifier allowlist | Not a substitute for domain-specific validation |
| Client-supplied severity | Severity is computed server-side | Rules are simple and need domain review |
| Unbounded event listing | API returns at most the latest 100 records | Pagination and retention controls are future work |\n| Review-state tampering | Protected review endpoint validates allowed states and writes state plus audit entry atomically | Shared key is not individual identity; database operators remain trusted |
| Browser key persistence | Key remains in React component memory | A browser session can still be inspected by its operator; do not use a privileged key on an untrusted device |
| Clickjacking / MIME sniffing | Django security response settings | HTTPS, HSTS and proxy settings must be configured in production |

## Safe-use boundaries

- The event intake endpoint records analyst-reported observations only. It never probes the submitted target.
- The rules engine is deterministic and must not be represented as a trained AI detector.
- Review history records the shared development-key actor, not a named individual; it must not be represented as non-repudiable per-user audit evidence.\n- The local API key is a development gate. Production requires OIDC or equivalent identity, scoped roles, rotation, rate limits, secure transport and monitoring.
- Keep `.env`, database files, private keys and wallet seed phrases out of Git.
- Do not deploy experimental smart contracts with real funds. Arrange independent review before production use.

## Review checklist before deployment

- [ ] Set `DEBUG=false` and a high-entropy secret.
- [ ] Restrict allowed hosts and CORS origins.
- [ ] Enforce HTTPS and secure cookies at the application/proxy boundary.
- [ ] Replace the shared key with managed identity and scoped authorization.
- [ ] Add structured audit logging, retention and backup/restore tests.
- [ ] Run dependency and static-analysis scans.
- [ ] Review privacy, data minimization and incident-response procedures.
