# AI, Web3 & Application Security Lab

A practical engineering portfolio project combining application security, a bounded AI-assisted investigation workflow, and local Ethereum smart-contract interaction. The repository is organized around testable modules and explicit security boundaries rather than claims of production readiness.

## Current capabilities

- **Django REST API:** validated security-event intake, deterministic severity classification, persistence, token authentication, and role-gated operations.
- **React + TypeScript:** event dashboard, token sign-in, AI explanation panel, review workflow, and local contract interface.
- **AI-assisted triage:** optional Groq-compatible explanation of a narrowly allowlisted event record. Output is advisory; a human must verify it.
- **Solidity / Hardhat:** `OwnerVault` contract, automated contract tests, local-node deployment and read scripts, and a wallet UI restricted to chain ID 31337.
- **Audit history:** status transitions are written atomically with the authenticated actor recorded where token authentication is used.

## Architecture and technology

| Layer | Technology | Responsibility |
|---|---|---|
| API | Python, Django, Django REST Framework | Validation, auth, roles, event persistence |
| Frontend | React, TypeScript, Vite | Analyst workflow and local wallet UI |
| Database | SQLite locally; PostgreSQL via `DATABASE_URL` | Event and audit records |
| AI | Python, httpx, Groq-compatible API | Bounded explanation of reported events |
| Web3 | Solidity 0.8.24, Hardhat, ethers v6 | Local contract tests and interaction |
| Quality | Django tests, pytest, TypeScript build, Hardhat | Regression and build checks |

## Repository map

```text
backend/                 Django API, models, migrations and tests
frontend/                React + TypeScript dashboard
ai-agents/               Standalone bounded Groq adapter and tests
blockchain/               Solidity contract, Hardhat scripts and tests
practice/                 Python security assessment exercises
docs/                     Architecture, security notes and demo guides
.github/workflows/        Automated quality checks
```

## Local setup

Use Python 3.11+, Node.js 20+, and npm. Start with synthetic data and a local development environment.

### 1. Backend

From the repository root:

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py create_lab_roles
python manage.py createsuperuser
python manage.py runserver
```

Create an analyst account in Django admin or use the superuser after assigning it to the `analyst` group. For a local demo only, the project supports a shared `X-Lab-API-Key` compatibility path while `DEBUG=true`; token authentication is the preferred integrated workflow. Do not use the shared key in a deployed environment.

Health endpoint: `http://127.0.0.1:8000/api/health/`

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Sign in with the Django analyst account in the AI panel. The token is held in React memory and is not written to browser storage. Set `VITE_API_BASE_URL` only when the API is hosted at a different origin; configure the matching backend CORS origin.

### 3. Optional AI provider

Set `GROQ_API_KEY` as a private server-side environment variable for the Django process. Optionally set `LLM_MODEL` and `LLM_BASE_URL`. Never put the provider key in a Vite variable, frontend code, repository file, issue, or chat message.

Only synthetic or sanitized records should be sent to an external AI provider. The adapter sends an allowlist of event type, severity, rule explanation and bounded analyst context. It does not send target hostnames, record identifiers, credentials or arbitrary model tools. Provider output is not proof and must be reviewed.

### 4. Local Solidity demonstration

See [Local end-to-end demo](docs/LOCAL_END_TO_END_DEMO.md). The contract workflow uses a disposable Hardhat chain with chain ID 31337. Never connect a funded wallet or use mainnet for this demonstration.

## API overview

| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/v1/auth/token/` | Username/password; returns DRF token |
| GET | `/api/v1/auth/me/` | Authenticated |
| POST | `/api/v1/auth/logout/` | Authenticated; deletes token |
| GET / POST | `/api/v1/events/` | Researcher, analyst or admin role |
| POST | `/api/v1/events/{id}/review/` | Analyst/admin |
| GET | `/api/v1/events/{id}/history/` | Analyst/admin |
| POST | `/api/v1/events/{id}/ai-analysis/` | Analyst/admin; requires server-side AI key |

Send token requests with `Authorization: Token <token>`. See [Authentication and AI API notes](docs/AUTH_AND_AI_API.md).

## Verification

Run the checks from the relevant directories:

```bash
# Django
cd backend
python manage.py check
python manage.py test security
python -m pytest tests

# React
cd ../frontend
npm run build

# Solidity
cd ../blockchain
npm install
npx hardhat compile
npm test

# Standalone AI adapter
cd ../ai-agents
pip install -r requirements.txt
pytest -q
```

GitHub Actions checks the Django app, React production build, Solidity compile/tests, bounded AI adapter and Python assessment exercises. A green CI run proves those automated checks passed at the tested commit; it does not prove a live provider call, browser session, wallet connection or local transaction.

## Security boundaries and known limitations

- Event severity is assigned by a deterministic Python ruleset. It is not a trained ML detector, live sensor or network scanner.
- Events are analyst-reported observations. The API does not probe, resolve, scan or connect to submitted targets.
- AI analysis is optional, bounded and advisory. No shell execution, autonomous tools, remediation, or transaction signing is exposed to the model.
- DRF token authentication is persistent until logout or manual revocation. Anonymous login attempts are throttled, but this is not a short-lived OAuth/OIDC session. Production requires token expiry/rotation, MFA/SSO, account recovery and stronger abuse monitoring.
- Token-authenticated event records are scoped to their creating user, including review, history and AI endpoints. Legacy shared-key records remain unowned and are accessible only through the DEBUG-only compatibility path. This is single-user ownership, not organization/tenant administration. Do not store real customer or confidential incident data.
- The OwnerVault is an educational example and has not been independently audited. Its browser workflow is intended only for local Hardhat chain 31337.
- No production deployment, live monitoring, automated blocking, mainnet interaction or real-fund handling is claimed.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Security notes](docs/SECURITY_NOTES.md)
- [Authentication and AI API](docs/AUTH_AND_AI_API.md)
- [Local end-to-end demo](docs/LOCAL_END_TO_END_DEMO.md)
- [Live technical assessment playbook](docs/LIVE_ASSESSMENT_PLAYBOOK.md)

## Maintainer

Built and maintained by [Moana-star](https://github.com/Moana-star).
