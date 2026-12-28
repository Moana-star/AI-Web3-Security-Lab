# AI, Web3 & Application Security Lab

A practical engineering lab that brings together application security, explainable AI workflows and Ethereum smart-contract assurance. It is built around working, independently testable modules—not broad claims that every capability is production-ready.

**Current integrated workflow:** a Django REST API accepts an analyst-reported security event, validates it, applies a transparent Python ruleset, persists the event and its explanation, and returns the record to a React + TypeScript dashboard.

## Technology

| Layer | Technology | Responsibility |
|---|---|---|
| Backend | Python, Django, Django REST Framework | API, validation, persistence and access control |
| Frontend | React, TypeScript, Vite | Security operations dashboard |
| Database | SQLite locally; PostgreSQL through `DATABASE_URL` | Event records |
| AI engineering | Python + Groq API | Bounded model-assisted explanation of supplied events |
| Web3 | Solidity, Hardhat | Contract assurance and local Ethereum testing |
| Quality | Django tests, pytest, TypeScript build, Hardhat | Regression and build checks |

## Repository map

```text
.
├── backend/                 # Django API, models, migrations and tests
├── frontend/                # React + TypeScript dashboard
├── ai-agents/               # Deterministic demo and Groq-backed AI adapter
├── blockchain/              # Solidity / Hardhat workspace
├── practice/                # Standalone live-assessment coding exercises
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

Create a local `.env` from the root `.env.example`, then set a unique `LAB_API_KEY` and `DJANGO_SECRET_KEY`. Never commit real values.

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

## AI agent: Groq free API

The agent uses Groq's OpenAI-compatible chat completions endpoint. The default model is `openai/gpt-oss-120b`; model availability and free-tier limits can change, so check your Groq console if the account rejects that model.

1. Create a free account and API key at [Groq Console](https://console.groq.com/keys).
2. Copy `ai-agents/.env.example` to a private local `.env` file (do not commit it).
3. Set `GROQ_API_KEY` to your own key. The optional `LLM_MODEL` can be changed to another model currently enabled for your account.
4. Install dependencies and run the adapter tests:

```bash
cd ai-agents
python -m pip install -r requirements.txt
pytest -q
```

The adapter sends only `event_type`, `severity` and a bounded `description` field. It does not send arbitrary event fields, credentials or environment variables. A 429 response is surfaced as a rate-limit message rather than retried in a loop.

**Privacy boundary:** this is a free-tier external AI service. Use synthetic or sanitized test events only. Do not submit customer records, IP/user identifiers, internal incident details, secrets, tokens, private keys or confidential production logs. Review the provider's current data-use terms before any broader use.

The model explains supplied evidence; it does not independently verify it, scan systems, execute commands, call unrestricted tools, approve remediation, sign blockchain transactions or modify infrastructure. A human analyst remains responsible for decisions.

## First end-to-end security workflow

1. The analyst submits a hostname, event category and optional context.
2. Django validates the input and checks the API key.
3. The Python rules engine assigns severity and a human-readable explanation.
4. Django stores the event in the database.
5. The API returns the persisted record to the React dashboard.
6. The optional AI adapter can explain a sanitized event record as a separate analyst-assist step.

The current rules inspect only the submitted report. They do **not** scan, resolve, connect to or otherwise interact with the target. They are not a trained ML model, live network sensor or autonomous response system.

## Web3 / Solidity

The Hardhat workspace contains the educational `OwnerVault` contract and unit tests. GitHub Actions compiles and tests the contract. Keep deployments on a local Hardhat network for the assessment; do not use mainnet funds or real private keys. The dashboard includes a read-only EIP-1193 wallet connection panel for injected wallets such as MetaMask. It displays the connected account and chain only; contract reads/writes and transaction signing are not enabled.

## Live technical assessment preparation

Read [`docs/LIVE_ASSESSMENT_PLAYBOOK.md`](docs/LIVE_ASSESSMENT_PLAYBOOK.md) for practical tasks and follow-up questions across Python, Django, React, Solidity/Web3, AI agents and cybersecurity. The first Python exercise includes a reference implementation and edge-case tests:

```bash
python -m pip install pytest
python -m pytest practice/python_security -q
```

The exercise is also included in GitHub Actions. Use the reference implementation to study the validation approach, then close the file and reproduce it independently before rehearsal.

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
npm install
npx hardhat compile
npm test
```

```bash
cd ai-agents
pip install -r requirements.txt
pytest -q
```

GitHub Actions runs Django checks, Python tests, the React/TypeScript production build, Solidity compile/tests, AI adapter tests and the standalone Python assessment exercises.

## Security boundaries

- Keep secrets out of source control. Use environment variables or a secrets manager for deployed environments.
- Set `DJANGO_DEBUG=false`, a high-entropy `DJANGO_SECRET_KEY`, explicit `DJANGO_ALLOWED_HOSTS`, HTTPS and appropriately scoped CORS origins before deployment.
- The API key is a development access gate, not a full identity platform. Production should use managed identity/OIDC, key rotation, per-user authorization and audit controls.
- Never send real credentials, private keys, wallet seed phrases or sensitive production data to external AI services.
- Smart-contract examples are for local testing until independently reviewed. Passing tests does not establish contract security.
- No automated blocking, live network scanning, real trading or mainnet transaction execution is provided.

## Roadmap

- [x] Django REST API foundation and event persistence
- [x] Explainable deterministic security classification
- [x] React + TypeScript dashboard with protected API connection\n- [x] Analyst review/reopen workflow with append-only status-transition history
- [x] Groq-compatible bounded AI adapter and mocked tests
- [x] Solidity compile/test workflow in CI
- [ ] Successful live Groq API smoke test using an operator-owned key
- [ ] Production-grade identity, roles and audit trail
- [x] Read-only injected-wallet connection and account/network display
- [ ] Contract interaction UI and local Hardhat deployment walkthrough
- [ ] PostgreSQL deployment configuration and operational monitoring
- [ ] Deployment hardening, threat-model review and recorded demonstration

## Maintainer

Built and maintained by [Moana-star](https://github.com/Moana-star).
