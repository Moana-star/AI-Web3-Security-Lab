# Authentication, roles and AI analysis

## Authentication model

The API supports Django REST Framework token authentication for the integrated workflow.
Create users through Django's administrative process, then assign each user to exactly
the permissions groups they need: `researcher`, `analyst`, or `admin`.

- Researchers can be granted read/report capabilities in endpoints that use
  `IsResearcherOrAbove`.
- Analysts and admins can request AI explanations and review records.
- Admins are reserved for administrative operations.

Tokens are sent as `Authorization: Token <token>`. The token endpoint is
`POST /api/v1/auth/token/` with `username` and `password`. The current-user
endpoint is `GET /api/v1/auth/me/`; logout is `POST /api/v1/auth/logout/`.

The pre-existing X-Lab-API-Key header remains available only while Django DEBUG is enabled,
for the compatibility demo. It is a shared development credential, does not represent
individual identity, and is disabled automatically when DEBUG is false.

## AI endpoint

`POST /api/v1/events/<uuid>/ai-analysis/` requires a token and analyst/admin group.
The server sends only the event type, severity, rule explanation and bounded analyst
context to the configured Groq-compatible endpoint. The browser never receives the
provider key. The model can explain the supplied record but cannot scan hosts,
execute commands, sign transactions, or modify infrastructure.

Configure `GROQ_API_KEY` as a server-side environment secret. AI output is advisory
and requires human review. A missing key returns HTTP 503; provider failures return
a safe error response.

## Local user setup

From the backend directory:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py shell
```

In the Django shell, assign the user to an existing role group (or create it):

```python
from django.contrib.auth.models import Group, User
user = User.objects.get(username="your-admin-username")
group, _ = Group.objects.get_or_create(name="admin")
user.groups.add(group)
```

Do not commit tokens, passwords, or provider API keys.
