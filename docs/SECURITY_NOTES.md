# Security notes and threat boundaries

## Assets

- Analyst-reported event records and context
- Django user credentials and persistent API tokens
- Django signing secret and database credentials
- Server-side Groq API key
- Local development wallet and disposable Hardhat test accounts

## Controls and limitations

| Threat | Current control | Limitation |
|---|---|---|
| Unauthenticated API access | DRF token authentication, authenticated permissions and anonymous login throttling | Persistent tokens; no MFA or short-lived token rotation |
| Role escalation | Django groups checked by endpoint permission classes | Admin/group assignment is an operator responsibility |
| Shared credential exposure | Legacy API-key fallback only when DEBUG is enabled | Shared key remains unsuitable for production |
| Malformed event input | DRF serializer validation and field bounds | Rules are simple and require domain-specific review |
| Client-supplied severity | Severity computed server-side | Deterministic rules are not a trained detector |
| AI prompt injection | Event fields are labelled untrusted; system prompt instructs model to ignore embedded instructions | Prompting is not a complete security boundary; output must be treated as untrusted |
| AI data over-sharing | Explicit allowlist and bounded fields; target and record ID excluded | Remaining event context may still contain sensitive text; use synthetic/sanitized records |
| Provider outage / abuse | HTTP timeout, safe error handling and explicit 429 response | No retry queue, provider circuit breaker or live SLA |
| Review-state tampering | Role-gated endpoint; state change and audit row are atomic | Database operators remain trusted |
| Cross-user data exposure | Owner-scoped event queries across list, review, history and AI endpoints | Per-user ownership is implemented; organization/tenant sharing and admin-wide access are not |
| Wallet network misuse | UI checks chain ID 31337 before contract calls | Browser wallet security remains the operator's responsibility |
| Contract vulnerabilities | Automated local tests and explicit educational scope | No independent audit; do not use real funds |

## Safe-use boundaries

- The event intake API records reported observations. It never probes, resolves or connects to the submitted target.
- The classification engine is deterministic Python logic, not a trained AI detector.
- AI explanations are advisory and may be wrong or manipulated. Verify evidence independently before taking action.
- Never send credentials, tokens, private keys, customer records or confidential incident details to the AI provider.
- The local contract is an educational sample, not audited production code. Use disposable Hardhat accounts and chain ID 31337 only.
- Do not deploy with real funds or enable automated response based on model output.

## Before any production deployment

- [ ] Replace DRF persistent tokens with managed OIDC/session design, MFA, expiry and rotation.
- [ ] Add organization/tenant-level access rules if shared team workspaces are introduced.
- [ ] Add monitoring, alerting, account recovery and token expiry/rotation.
- [ ] Enforce HTTPS, explicit hosts/CORS, secure secrets management and backups.
- [ ] Review data retention, privacy, consent and provider terms.
- [ ] Add AI output schema validation and human approval workflow.
- [ ] Run dependency, static-analysis and penetration tests.
- [ ] Obtain independent smart-contract review and formalize wallet custody policy.
