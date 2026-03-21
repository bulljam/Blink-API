# Blink

Blink is a URL shortener API built with FastAPI, SQLAlchemy, PostgreSQL, Alembic, and Pydantic v2. It provides short link creation, redirect handling, link lifecycle management, and click analytics through a REST interface.

## Features

- Create short URLs
- Redirect using short codes
- Support custom aliases
- Support expiration dates
- Track click counts
- Fetch link details
- Fetch link stats
- Deactivate links with a soft-delete style flag
- Health check endpoint
- OpenAPI docs at `/docs`, `/redoc`, and `/openapi.json`
- Checked-in OpenAPI YAML at `openapi.yaml`

## Tech Stack

- FastAPI
- SQLAlchemy 2.x ORM
- PostgreSQL
- Alembic
- Pydantic v2
- pydantic-settings
- pytest

## Project Structure

```text
app/
  api/
    routes/
  core/
  db/
  models/
  schemas/
  services/
  utils/
  main.py
alembic/
  versions/
tests/
requirements.txt
.env.example
README.md
```

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy the environment file and update the database URL:

```bash
cp .env.example .env
```

4. Create the PostgreSQL database.
5. Run migrations:

```bash
alembic upgrade head
```

## Run The API

```bash
uvicorn app.main:app --reload
```

## Run Tests

```bash
pytest
```

To run a smaller subset:

```bash
pytest tests/test_health.py tests/test_links.py
```

## API Endpoints

- `POST /api/v1/links`
- `GET /{short_code}`
- `GET /api/v1/links/{short_code}`
- `GET /api/v1/links/{short_code}/stats`
- `DELETE /api/v1/links/{short_code}`
- `GET /health`

## OpenAPI Specification

The repository includes a checked-in OpenAPI document at `openapi.yaml`.

You can also use the live FastAPI-generated docs while the app is running:

- `GET /openapi.json`
- `GET /docs`
- `GET /redoc`

## Example Requests

### Create a short URL

```http
POST /api/v1/links
Content-Type: application/json

{
  "original_url": "https://example.com/blog/fastapi",
  "custom_alias": "fastapi-guide",
  "expires_at": "2026-12-31T23:59:59+00:00"
}
```

Example response:

```json
{
  "id": 1,
  "original_url": "https://example.com/blog/fastapi",
  "short_code": "fastapi-guide",
  "short_url": "http://localhost:8000/fastapi-guide",
  "click_count": 0,
  "expires_at": "2026-12-31T23:59:59+00:00",
  "is_active": true,
  "created_at": "2026-03-20T12:00:00+00:00",
  "updated_at": "2026-03-20T12:00:00+00:00"
}
```

### Get details

```http
GET /api/v1/links/fastapi-guide
```

### Get stats

```http
GET /api/v1/links/fastapi-guide/stats
```

### Deactivate a link

```http
DELETE /api/v1/links/fastapi-guide
```

## Notes

- Production uses PostgreSQL through `DATABASE_URL`.
- Tests use isolated in-memory SQLite for speed and determinism.
- Redirect requests return `307 Temporary Redirect`.
- Duplicate aliases are protected in both the service layer and at the database level.
- In local development, `short_url` may appear longer than the original URL because responses use `http://127.0.0.1:8000/{short_code}`. URL shorteners become meaningfully shorter when the original URL is long or when the service uses a short production domain and compact aliases. For example, a production URL such as `https://blink.ly/fa1` is much shorter and more realistic than `http://127.0.0.1:8000/fastapi-guide`.
