# AI, Web3 & Application Security Lab

A practical engineering lab that brings together application security, explainable AI workflows and Ethereum smart-contract assurance. It is built around working, independently testable modules—not broad claims that every capability is production-ready.

**Current integrated workflow:** a Django REST API accepts an analyst-reported security event, validates it, applies a transparent Python ruleset, persists the event and its explanation, and returns the record to a React + TypeScript dashboard.

## Technology

| Layer | Technology | Responsibility |
|---|---|---|
| Backend | Python, Django, Django REST Framework | API, validation, persistence and access control |
| Frontend | React, TypeScript, Vite | Security operations dashboard |
| Database | SQLite locally; PostgreSQL through `DATABASE_URL` | Event records |
| AI engineering | Python + Groq API (OpenAI-compatible) | Read-only LLM explanation of supplied events |
| Web3 | Solidity, Hardhat | Contract assurance; wallet UI remains planned |
| Quality | Django tests, pytest, TypeScript build, Hardhat, GitHub Actions | Regression and build checks |

## Repository map

```text
.
├── backend/                 # Django API and original FastAPI example
├── frontend/                # React + TypeScript dashboard
├── ai-agents/               # Deterministic demo and Groq-backed LLM adapter
├── blockchain/              # Solidity / Hardhat workspace
├── docs/                    # Architecture, threat model and demo notes
└── .github/workflows/       # Automated quality checks
```

## Run locally

### Backend

Requires Python 3.11+.

```bash
cd backend
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py check
python manage.py runserver
```

Set `DJANGO_SECRET_KEY`, `LAB_API_KEY` and any database settings in your private environment. Never commit real values.

Health check: `http://127.0.0.1:8000/api/health/`

Protected event API: `http://127.0.0.1:8000/api/v1/events/`

Every event API request must include `X-Lab-API-Key`. The API fails closed if `LAB_API_KEY` is not configured.

### Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`, enter the same local API key configured for Django, and connect. The key is held in page memory only; it is not written to local storage. Submit an event to see it classified and saved, then refresh to verify persistence.

For a deployed frontend on a different origin, configure `VITE_API_BASE_URL` and set the backend's `CORS_ALLOWED_ORIGINS`. Never put a privileged API key in a Vite environment variable: Vite variables are shipped to the browser.

## AI security-event assistant (free-tier provider)

The optional model adapter uses Groq's OpenAI-compatible chat-completions endpoint. The default model is `openai/gpt-oss-20b`; model availability and free-tier limits are controlled by Groq and can change.

1. Create a free Groq account and generate an API key at [Groq Console](https://console.groq.com/keys).
2. Set `GROQ_API_KEY` in your private shell environment. Do not paste it into chat, source code, screenshots or GitHub.
3. Optionally override `LLM_MODEL` if the model is unavailable to your account.
4. Install the agent dependencies and run its tests:

```bash
cd ai-agents
python -m pip install -r requirements.txt
pytest -q
```

The adapter sends only `event_type`, `severity` and a bounded `description`. It does not receive credentials, environment variables, raw database records or wallet data. It has no tools and cannot execute commands, scan hosts, sign transactions, move funds or change infrastructure.

**Data caution:** use synthetic or sanitized test events only. Provider free-tier data handling and quotas may differ from paid services; do not send confidential customer data, personal data, credentials or production incident evidence.

## Solidity workspace

```bash
cd blockchain
npm install
npx hardhat compile
npm test
```

The OwnerVault contract is an educational example, not independently audited. Keep all demonstrations on a local Hardhat network; do not use real funds or mainnet.

## First end-to-end workflow

1. The analyst submits a hostname, event category and optional context.
2. Django validates the input and checks the API key.
3. The Python rules engine assigns severity and a human-readable explanation.
4. Django stores the event in the database.
5. The API returns the persisted record to the React dashboard.
6. The optional Groq adapter can explain a sanitized event record for analyst review; its output is advisory and is not an automated response.

The rules inspect only the submitted report. They do **not** scan, resolve, connect to or otherwise interact with the target. They are not a trained ML model, live network sensor or autonomous response system.

## Tests and quality checks

```bash
cd backend
python manage.py check
python -m pytest
```

```bash
cd frontend
npm run build
```

```bash
cd blockchain
npx hardhat compile
npm test
```

```bash
cd ai-agents
pytest -q
```

GitHub Actions runs the backend checks, Python tests, React production build, Solidity compile/tests and AI adapter tests.

## Security boundaries

- Keep secrets out of source control. Use a secrets manager for deployed environments.
- Set `DJANGO_DEBUG=false`, a high-entropy `DJANGO_SECRET_KEY`, explicit `DJANGO_ALLOWED_HOSTS`, HTTPS and appropriately scoped CORS origins before deployment.
- The API key is a development access gate, not a full identity platform. Production should use managed identity/OIDC, key rotation, per-user authorization and audit controls.
- Do not send real credentials, private keys, wallet seed phrases or sensitive production data to this lab or to a free-tier model API.
- Smart-contract examples are for local testing until independently reviewed. Passing tests does not establish contract security.
- No automated blocking, live network scanning, real trading or mainnet transaction execution is provided.

## Roadmap

- [x] Django REST API foundation and event persistence
- [x] Explainable deterministic security classification
- [x] React + TypeScript dashboard with protected API connection
- [x] Backend tests and frontend CI build
- [x] Solidity compile and test job in CI
- [x] Optional Groq-backed read-only event explanation adapter
- [ ] Live provider call with a privately configured key
- [ ] Wallet connection and local-only dApp interaction
- [ ] Production-grade identity, roles and audit trail
- [ ] Deployment hardening, threat-model review and recorded demonstration

## Maintainer

Built and maintained by [Moana-star](https://github.com/Moana-star).
