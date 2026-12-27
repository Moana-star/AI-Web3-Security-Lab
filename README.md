# AI, Web3 & Application Security Lab

A practical engineering lab that brings together application security, explainable AI workflows and Ethereum smart-contract assurance. It is built around working, independently testable modules—not broad claims that every capability is production-ready.

**Current integrated workflow:** a Django REST API accepts an analyst-reported security event, validates it, applies a transparent Python ruleset, persists the event and its explanation, and returns the record to a React + TypeScript dashboard.

## Technology

| Layer | Technology | Responsibility |
|---|---|---|
| Backend | Python, Django, Django REST Framework | API, validation, persistence and access control |
| Frontend | React, TypeScript, Vite | Security operations dashboard |
| Database | SQLite locally; PostgreSQL through `DATABASE_URL` | Event records |
| AI engineering | Python | Deterministic workflow foundation; model integration is a later phase |
| Web3 | Solidity, Hardhat, ethers.js (planned integration) | Contract assurance and wallet interaction |
| Quality | Django tests, pytest, TypeScript build, GitHub Actions | Regression and build checks |

## Repository map

```text
.
├── backend/
│   ├── config/              # Django settings and URL configuration
│   ├── security/            # Event model, API, rules, migrations and tests
│   ├── app/                 # Original FastAPI teaching example
│   └── manage.py
├── frontend/
│   └── src/                 # React + TypeScript dashboard
├── ai-agents/               # Deterministic tool-use example
├── blockchain/              # Solidity / Hardhat workspace
├── docs/                    # Architecture, threat model and demo notes
├── .github/workflows/       # Automated quality checks
└── .env.example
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
```

Create a local `.env` from the root `.env.example`, then set a unique `LAB_API_KEY` and `DJANGO_SECRET_KEY`. Export those values into your shell or use your preferred environment loader. Never commit real values.

```bash
cd backend
python manage.py migrate
python manage.py check
python manage.py runserver
```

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

## First end-to-end workflow

1. The analyst submits a hostname, event category and optional context.
2. Django validates the input and checks the API key.
3. The Python rules engine assigns severity and a human-readable explanation.
4. Django stores the event in the database.
5. The API returns the persisted record to the React dashboard.

The current rules inspect only the submitted report. They do **not** scan, resolve, connect to or otherwise interact with the target. They are not a trained ML model, live network sensor or autonomous response system.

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

GitHub Actions runs Django checks, the Python test suite and a strict TypeScript production build for pushes and pull requests.

## Security boundaries

- Keep secrets out of source control. Use a secrets manager for deployed environments.
- Set `DJANGO_DEBUG=false`, a high-entropy `DJANGO_SECRET_KEY`, explicit `DJANGO_ALLOWED_HOSTS`, HTTPS and appropriately scoped CORS origins before deployment.
- The API key is a development access gate, not a full identity platform. Production should use managed identity/OIDC, key rotation, per-user authorization and audit controls.
- Do not send real credentials, private keys, wallet seed phrases or sensitive production data to this lab.
- Smart-contract examples are for local testing until independently reviewed. Passing tests does not establish contract security.
- No automated blocking, live network scanning, real trading or mainnet transaction execution is provided.

## Roadmap

- [x] Django REST API foundation and event persistence
- [x] Explainable deterministic security classification
- [x] React + TypeScript dashboard with protected API connection
- [x] Backend tests and frontend CI build
- [ ] Production-grade identity, roles and audit trail
- [ ] Evidence-backed AI investigation assistant with bounded tools
- [ ] Solidity security test suite and local wallet interaction
- [ ] PostgreSQL deployment configuration and operational monitoring
- [ ] Deployment hardening, threat-model review and recorded demonstration

## Maintainer

Built and maintained by [Moana-star](https://github.com/Moana-star).
