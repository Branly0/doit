# Doit API

FastAPI service foundation for PostgreSQL-backed notifications with real-time WebSocket delivery.

## Local setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Set `DATABASE_URL` in `.env` to a reachable PostgreSQL database, then run:

```bash
docker compose up -d postgres
alembic upgrade head
uvicorn app.main:app --reload
```

To run the complete development stack in Docker (the API source is bind-mounted and
Uvicorn reloads automatically when files change):

```bash
docker compose up --build
docker compose exec api alembic upgrade head
```

Stop the stack with `docker compose down`; add `-v` when you also want to remove the
local PostgreSQL volume.

The API is available at `http://localhost:8000`; OpenAPI documentation is at `/docs`.

## Notifications

Create a notification with `POST /api/v1/notifications`, list notifications with
`GET /api/v1/notifications?recipient_id=<uuid>`, and connect to
`ws://localhost:8000/api/v1/notifications/ws/<uuid>`.

The notification is committed to PostgreSQL before it is broadcast to all active connections
for that recipient. The in-memory WebSocket manager is intended for a single application
process; deploy a shared pub/sub adapter when running multiple workers.

## Users and todos

Create a user with `POST /api/v1/users`:

```json
{"name": "Alex", "email": "alex@example.com"}
```

Create, list, update, and delete todos with:

- `POST /api/v1/todos`
- `GET /api/v1/todos?user_id=<uuid>&is_done=false`
- `GET /api/v1/todos/<uuid>`
- `PATCH /api/v1/todos/<uuid>`
- `DELETE /api/v1/todos/<uuid>`

Every todo has a `name`, `priority`, `type`, `notes`, and `is_done` field. Scheduling
fields depend on the type:

- `recurring` requires `frequency` and `preferred_time`.
- `one_time` requires `start_time` and `end_time`.
- `continuous` does not accept scheduling fields.
