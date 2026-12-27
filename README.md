# AI, Web3 & Application Security Lab

A practical engineering workspace for building and reviewing small systems across AI agents, Ethereum smart contracts, and API security.

This repository is intentionally built around working examples rather than broad claims. Each module includes a clear purpose, setup instructions, and tests or verification steps. The aim is to make design decisions visible and explainable in a technical review.

## What is here

| Area | Focus | Current implementation |
|---|---|---|
| API security | Input validation, authentication boundaries, safe defaults | FastAPI service with API-key protection and tests |
| AI agents | Tool use, validation, failure handling | Small deterministic agent workflow with a mock market-data tool |
| Web3 | Solidity, access control, transaction safety | Owner-controlled vault contract and Hardhat tests |
| Documentation | Architecture and assessment walkthrough | Architecture notes, threat model, demo guide |

## Repository layout

```text
.
├── backend/                 # FastAPI application
│   ├── app/
│   └── tests/
├── ai-agents/               # Tool-using agent example
├── blockchain/              # Solidity contract and Hardhat tests
├── docs/                    # Architecture, security notes and demo guide
├── .env.example
├── .gitignore
└── README.md
```

## Quick start

### 1. API security service

Requires Python 3.11 or newer.

```bash
cd backend
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp ../.env.example .env
uvicorn app.main:app --reload
```

The API listens at `http://127.0.0.1:8000`. Interactive API documentation is at `/docs`.

For local development, set `APP_API_KEY` in the environment before starting the server. The example configuration is for local demonstration only; use a secrets manager and a proper identity provider in production.

Run tests:

```bash
pytest
```

### 2. AI agent example

```bash
cd ai-agents
python -m venv .venv
# Activate the environment, then:
pip install -r requirements.txt
python run_demo.py
```

The demo uses a deterministic local tool, so it can be run without a paid model key. It demonstrates a narrow agent loop: accept a request, validate it, call a tool, handle tool errors, and return a bounded result. It is not presented as an autonomous production agent.

### 3. Solidity contract

Requires Node.js 20 or newer.

```bash
cd blockchain
npm install
npx hardhat test
```

The contract is designed for local testing. Do not send real funds to an unreviewed contract or deploy it to mainnet.

## Security and scope

- Never commit API keys, wallet seed phrases, private keys, or production credentials.
- `.env` files are ignored by Git; use `.env.example` for variable names only.
- The API-key middleware is a teaching example, not a replacement for OAuth/OIDC, managed identity, rotation, or a production gateway.
- The agent's local tool returns sample data. Connect a real provider only after adding authentication, rate limits, timeouts, schema validation, and cost controls.
- The Solidity example has not undergone an independent audit. Passing local tests does not prove a contract is secure.
- No live network scanning, automated blocking, real trading, or mainnet transaction execution is included.

## Assessment walkthrough

Start with [the demo guide](docs/DEMO_GUIDE.md), then review:
1. [Architecture](docs/ARCHITECTURE.md)
2. [Threat model and controls](docs/SECURITY_NOTES.md)
3. The API tests in `backend/tests/`
4. The contract tests in `blockchain/test/`

## Project status

This is an evolving portfolio and practical assessment lab. The README describes the intended contents; use the tests and demo guide to verify what is currently runnable. Features are not described as production-ready merely because a sample implementation exists.

## Maintainer

Built and maintained by [Moana-star](https://github.com/Moana-star).
