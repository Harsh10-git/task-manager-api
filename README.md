# Task Manager API

[![CI](https://github.com/Harsh10-git/task-manager-api/actions/workflows/ci.yml/badge.svg)](https://github.com/Harsh10-git/task-manager-api/actions/workflows/ci.yml)

A REST API for managing personal tasks, built with FastAPI. Users sign up, log in to get a JWT access token, and manage their own tasks. Each user can only see and edit their own tasks.

**Live demo:** https://task-manager-api-m990.onrender.com (interactive docs at [/docs](https://task-manager-api-m990.onrender.com/docs)). Hosted on a free tier, so the first request after idle can take up to a minute.

## Features

- Signup and login with bcrypt password hashing and JWT access tokens
- Full task CRUD (create, read, update, delete) with title, description, status, due date and owner
- Per-user data isolation: other users' tasks return 404
- Pagination (`skip`, `limit`) and filtering by status
- Input validation with Pydantic and proper HTTP status codes (201, 204, 401, 404, 409, 422)
- 28 automated tests with pytest, run on every push by GitHub Actions
- Dockerfile for consistent builds
- Auto-generated interactive API docs (Swagger UI) at `/docs`

## Tech stack

Python 3.12, FastAPI, SQLAlchemy 2.0, SQLite (local) and PostgreSQL (deployed), Pydantic, bcrypt, PyJWT, pytest, Docker, GitHub Actions, Render

## Setup

```bash
git clone https://github.com/Harsh10-git/task-manager-api.git
cd task-manager-api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs to try the API.

Run the tests:

```bash
python -m pytest -v
```

Run with Docker:

```bash
docker build -t task-manager-api .
docker run --rm -p 8000:8000 -e SECRET_KEY="change-me-to-a-long-random-string" task-manager-api
```

## Configuration

| Variable | Purpose | Default |
|---|---|---|
| `SECRET_KEY` | Key used to sign JWTs. Set a long random value in production. | insecure dev value |
| `DATABASE_URL` | Database connection URL (PostgreSQL in production). | `sqlite:///./tasks.db` |

To use PostgreSQL instead of SQLite, set `DATABASE_URL` to a PostgreSQL URL (the app adds the psycopg2 driver prefix automatically). The deployed demo runs on PostgreSQL.

## API endpoints

| Method | Path | Auth | Description | Success |
|---|---|---|---|---|
| GET | `/health` | No | Health check | 200 |
| POST | `/auth/signup` | No | Create an account | 201 |
| POST | `/auth/login` | No | Get a JWT access token | 200 |
| GET | `/auth/me` | Yes | Current user | 200 |
| POST | `/tasks` | Yes | Create a task | 201 |
| GET | `/tasks` | Yes | List my tasks (`?status=`, `skip`, `limit`) | 200 |
| GET | `/tasks/{id}` | Yes | Get one of my tasks | 200 |
| PATCH | `/tasks/{id}` | Yes | Update fields of my task | 200 |
| DELETE | `/tasks/{id}` | Yes | Delete my task | 204 |

## How it works

- **Layers:** routers (`app/routers`) handle HTTP, Pydantic schemas (`app/schemas.py`) validate input and shape output, and SQLAlchemy models (`app/models.py`) map to database tables.
- **Passwords:** stored only as bcrypt hashes with a per-user salt, never in plain text.
- **Auth flow:** `POST /auth/login` checks the password and returns a signed JWT (30-minute expiry). Protected routes use a `get_current_user` dependency that verifies the token signature and expiry, then loads the user.
- **Ownership:** every task query filters by the logged-in user's id, so another user's task looks the same as a task that doesn't exist (404, not 403, to avoid leaking that it exists).
- **Database sessions:** each request gets its own SQLAlchemy session through dependency injection and closes it when the request ends. Tests swap in an in-memory database the same way.

## Limitations and next steps

- Tables are created with `create_all`; a migration tool like Alembic would be the next step.
- No refresh tokens or password reset yet.
- Local development defaults to SQLite; the hosted demo uses a free PostgreSQL instance, which has no backups and expires after 30 days.