# Task Manager API

[![CI](https://github.com/Harsh10-git/task-manager-api/actions/workflows/ci.yml/badge.svg)](https://github.com/Harsh10-git/task-manager-api/actions/workflows/ci.yml)

A REST API for managing personal tasks, built with FastAPI. Users sign up, log in to get a JWT access token, and manage their own tasks. Each user can only see and edit their own tasks.

**Live demo:** https://task-manager-api-m990.onrender.com
- Interactive docs (Swagger UI): https://task-manager-api-m990.onrender.com/docs
- Health check: https://task-manager-api-m990.onrender.com/health

> Note: The API has no `GET /` route, so opening the base URL directly returns `{"detail":"Not Found"}`. This is expected — use `/docs` or `/health` above to verify the API is running.
>
> Hosted on a free tier, so the first request after idle can take up to a minute.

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

Python 3.12, FastAPI, SQLAlchemy 2.0, SQLite, Pydantic, bcrypt, PyJWT, pytest, Docker, GitHub Actions

## Setup

```bash  
git clone https://github.com/Harsh10-git/task-manager-api.git  
cd task-manager-api  
python3 -m venv .venv  
source .venv/bin/activate  
pip install -r requirements-dev.txt  
uvicorn app.main:app --reload  
