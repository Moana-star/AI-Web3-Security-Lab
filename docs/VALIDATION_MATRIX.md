# Validation matrix

This project separates automated regression checks from operator-run integration evidence.

| Area | Automated check | Manual evidence still required |
|---|---|---|
| Django API | Django system checks and API tests | Start the API locally and exercise sign-in and event intake |
| Authentication | Token issuance, logout, role permissions, anonymous login throttle | Create a local analyst account and verify the browser session |
| Authorization | Cross-user event list, review, history and AI access tests | Confirm a second account cannot see the first account's records |
| AI service | Mocked provider response, allowlist/data-minimization, missing key, rate limit, timeout and malformed response tests | Make one real request with a private server-side Groq key and synthetic data |
| React | TypeScript/Vite production build | Verify sign-in, event refresh, review and AI explanation in a browser |
| Solidity | Hardhat compile and unit tests | Start local node, deploy OwnerVault, connect MetaMask on chain 31337 and confirm a local deposit |
| Documentation | Reviewed setup and safety instructions | Follow the walkthrough on a clean machine and capture reproducible evidence |

## Current claims policy

- A green CI run means the listed automated jobs passed for that exact commit.
- Mocked AI tests do not prove the external provider is reachable or that an account has quota.
- A successful frontend build does not prove browser/API CORS, authentication or wallet flows work end to end.
- Solidity unit tests do not establish that a contract is secure or audited.
- Only claim a manual step as complete after recording the actual result.

## Portfolio evidence to retain

1. Commit SHA and successful GitHub Actions run URL.
2. Django API test output including the owner-isolation and login-throttle tests.
3. Browser screenshots showing the signed-in analyst, a synthetic event, and its review history.
4. Sanitized AI output with the human-review warning; never include API keys or confidential incident data.
5. Hardhat test output and local transaction receipt from chain ID 31337.
