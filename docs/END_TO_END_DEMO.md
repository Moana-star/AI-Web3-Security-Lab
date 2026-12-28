# End-to-end local demonstration

This lab is intended for synthetic data and a local Hardhat chain. Do not use mainnet,
real funds, production targets, or real customer records for this demonstration.

## 1. Start the backend

1. Create a private backend `.env` from `.env.example`.
2. Set a unique `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=true`, and a local
   `GROQ_API_KEY` only if you want to test live AI analysis.
3. Install backend requirements, run migrations, create a Django superuser,
   and assign the user to the `admin` group.
4. Start Django with `python manage.py runserver`.

## 2. Authenticate

Request a token at `POST /api/v1/auth/token/`, then use
`Authorization: Token <token>` for authenticated endpoints.
Check `GET /api/v1/auth/me/` to inspect the assigned role.

## 3. Submit and investigate an event

Submit a synthetic event using the existing event intake API. Review the deterministic
severity and explanation first. Analysts/admins may request the AI explanation endpoint.
Treat the model response as advisory, compare it with the original record, and record
the human review through the review endpoint.

## 4. Deploy the contract locally

In `blockchain/`, install dependencies, then run:

```bash
npx hardhat node
```

In a second terminal:

```bash
npx hardhat run scripts/deploy-local.js --network localhost
```

Copy the reported contract address and inspect it with:

```bash
OWNER_VAULT_ADDRESS=0x... npx hardhat run scripts/read-local.js --network localhost
```

Use only Hardhat's disposable local accounts and local chain. The sample vault is
educational and has not received an independent security audit.

## 5. Verify

Run the Django test suite, React production build, Solidity compile/tests and AI
adapter tests. A green CI run verifies the jobs that actually ran; it does not
replace a live provider check, manual browser test, threat model, or contract audit.
