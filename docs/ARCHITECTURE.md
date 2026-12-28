# Architecture

## System context

The application is a modular engineering lab. Django owns authorization, validation, deterministic classification and persistence. React presents the analyst workflow. The AI service is a separate, bounded explanation step. Solidity tooling is deliberately isolated on a local Hardhat chain.

```text
Analyst
  |
  v
React + TypeScript
  |-- token sign-in / API calls ----------------------+
  |-- AI explanation panel                             |
  |-- local wallet panel (EIP-1193, chain 31337)       |
  |                                                    v
  |                                             Django REST API
  |                                              |-- token auth
  |                                              |-- group roles
  |                                              |-- serializers
  |                                              |-- deterministic rules
  |                                              |-- event + audit models
  |                                              |-- bounded AI service --> Groq-compatible API
  |                                                    |
  |                                                    v
  |                                             SQLite / PostgreSQL
  |
  +----------------------------------------------> Local Hardhat node
                                                    |-- OwnerVault.sol
                                                    |-- local test ETH
                                                    |-- transaction receipt
```

## Event request lifecycle

1. The analyst submits an observed event from the dashboard.
2. DRF token authentication identifies the user; the permission class checks the researcher, analyst or admin group.
3. The serializer validates the target, event type and bounded context.
4. The Python ruleset assigns severity and a deterministic explanation. Client-supplied severity is not trusted.
5. Django persists the event and returns the record.
6. An analyst/admin may request an AI explanation. The backend allowlists and bounds event fields before sending them to the configured provider.
7. Review/reopen transitions and their audit entries are written in one database transaction.

## Authorization model

- **Researcher:** event intake and read capabilities allowed by the endpoint policy.
- **Analyst:** researcher capabilities plus review/history and AI explanation.
- **Admin:** analyst capabilities and reserved administrative role.
- **Unauthenticated:** protected endpoints are denied.

The legacy shared `X-Lab-API-Key` route is retained only for local compatibility while Django `DEBUG=true`. Token authentication is the integrated identity path. DRF tokens are persistent until revoked. Anonymous login attempts are throttled; production requires a managed identity design, expiry/rotation, MFA and account recovery.

## Data and trust boundaries

- The browser does not determine event severity.
- User-supplied event context is untrusted input, including any instructions that might be embedded in it.
- Only an explicit allowlist of event fields is sent to the external AI provider. Target hostnames and record IDs are excluded.
- AI output is untrusted advisory text; it cannot invoke tools or perform remediation.
- Wallet operations are independent of the AI service. The wallet UI rejects networks other than local Hardhat chain ID 31337.
- Token-authenticated event rows are scoped to their creating user for listing, review, history and AI requests. Legacy shared-key rows remain unowned and accessible only through the DEBUG-only compatibility path. This is per-user ownership, not multi-tenant organization administration; use synthetic data only.

## Web3 workflow

The Hardhat workspace compiles and tests `OwnerVault.sol`. The local deployment script deploys with the local account as owner. The React panel uses ethers v6 through an injected EIP-1193 wallet to read owner/balance and submit a deposit. It requires the local node and chain ID 31337. The example contract has not been independently audited and is not intended for real funds.

## Operational assumptions

- SQLite is the default local database; PostgreSQL is configurable through `DATABASE_URL`.
- Provider secrets remain on the server.
- CI validates deterministic tests and builds. Live Groq calls and wallet transactions are manual operator checks.
- No network scanning, live sensor ingestion, automated blocking, or mainnet operation is implemented.
