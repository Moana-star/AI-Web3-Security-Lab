# Live assessment demo guide

A suggested walkthrough for a 30–45 minute technical discussion. Run each command before the meeting; avoid a first-time dependency install during the call.

## 1. Explain the structure

"The repository has three deliberately small examples: a protected API, a tool-using agent workflow, and a Solidity contract with local tests. I kept them separate so I can explain the trust boundary and test each part."

## 2. API security

From the backend directory:

~~~bash
python -m venv .venv
# Activate the environment
pip install -r requirements.txt
pytest
uvicorn app.main:app --reload
~~~

Show that GET /health is public, POST /v1/analyze returns 401 without the header, the same route accepts the local demo key, and invalid input returns 422.

Be clear: this endpoint validates input and returns a sample response. It does not scan a server or identify real vulnerabilities.

## 3. Agent workflow

From the ai-agents directory:

~~~bash
pip install -r requirements.txt
python run_demo.py
~~~

Explain the tool interface, validation before the call, checking the result, and the error path. This is deterministic tool-use demonstration, not an LLM agent or live exchange integration.

## 4. Solidity

From the blockchain directory:

~~~bash
npm install
npx hardhat test
~~~

Walk through the owner restriction, deposit event, withdrawal checks, and tests. Explain what the tests establish and what they do not establish.

## Honest presentation

Only describe commands that you have run successfully on your machine as verified. If an environment or dependency fails, show the relevant code and explain the next debugging step rather than claiming the test passed. Do not share private keys, wallet seed phrases, API credentials, or account tokens during screen sharing.
