# Authentication, roles and AI analysis

## Authentication model

The API uses Django REST Framework token authentication. Create users through Django admin, then assign only the required Django group: `researcher`, `analyst`, or `admin`.

- Researchers can create and read their own event records.
- Analysts and admins can review their own events, inspect their audit history and request AI explanations.
- Users cannot read, review or request AI analysis for another user's event. The API returns 404 for out-of-scope event IDs to avoid confirming their existence.
- Admin group membership does not bypass event ownership in this single-user workspace model.

Tokens are sent as `Authorization: Token <token>`. The endpoint is `POST /api/v1/auth/token/` with `username` and `password`. Login attempts are throttled through DRF's anonymous throttle. Current user is `GET /api/v1/auth/me/`; logout is `POST /api/v1/auth/logout/` and revokes the user's current DRF token.

DRF tokens are persistent until logout or manual revocation. This is a learning/portfolio authentication foundation, not a full identity platform: production use requires short-lived credentials or OIDC, refresh/rotation, MFA, account recovery and stronger abuse monitoring.

The legacy `X-Lab-API-Key` header remains available only while Django `DEBUG=true`. It is a shared local compatibility credential and can access only unowned legacy event records. It is disabled when `DEBUG=false`.

## Event ownership

New token-authenticated event records are assigned to the creating Django user. List, review, history and AI endpoints scope queries to that owner. The nullable owner field exists only to preserve older local shared-key records during migration; those records are not exposed to token-authenticated accounts.

## AI endpoint

`POST /api/v1/events/<uuid>/ai-analysis/` requires an authenticated analyst/admin and ownership of the event. The server sends only event type, severity, rule explanation and bounded analyst context to the configured Groq-compatible endpoint. Target hostname and record ID are excluded. The browser never receives the provider key.

Configure `GROQ_API_KEY` as a server-side environment secret. AI output is advisory and requires human review. A missing key returns HTTP 503; provider failures return safe error responses.

## Local user setup

From the backend directory:

```bash
python manage.py migrate
python manage.py create_lab_roles
python manage.py createsuperuser
```

Use Django admin to add the test user to the `analyst` group. Do not commit tokens, passwords or provider API keys.
