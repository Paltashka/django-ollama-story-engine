# Django Stories — AI-Powered Text Adventure App

Interactive app for creating text adventures using Ollama (tinyllama). Enter a topic, choose story branches, and chapters are generated asynchronously via Celery.

## Stack

- **Python 3.13**, Django 5.x
- **PostgreSQL** — database
- **Redis** — Celery broker
- **Ollama** — local LLM (tinyllama model)
- **Celery** — async chapter generation
- **Django REST Framework** — API
- **Bootstrap 5** — UI

## Features

- **Register, login, logout**
- **Stories** — visible only to the owner
- **Chapters** — content, choice options, status (pending / done / failed)
- **API** — `GET /api/chapter/<id>/`, `POST /api/chapter/<id>/choose/`
- **Polling** — dynamic page updates during generation

---

## Quick Start (Docker)

To run everything:

```bash
docker compose up
```

Copy `.env.example` to `.env` and set `DJANGO_SECRET_KEY` (required). Same file must define `DB_NAME`, `DB_USER`, `DB_PASSWORD`: the **db** container and **web** / **celery_worker** read them (Postgres gets `POSTGRES_*` from those). Generate key: `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`.

After startup:

- **App:** http://localhost:8000
- **Superuser:** `admin` / `admin`
- **tinyllama model** is pulled automatically via the `ollama-pull` service

### What happens with `docker compose up`

1. **db** — PostgreSQL 16
2. **redis** — Redis 7
3. **ollama** — Ollama server
4. **ollama-pull** — waits for Ollama, then runs `POST /api/pull` for `tinyllama`
5. **web** — Django (migrate → create_superuser_custom → runserver)
6. **celery_worker** — Celery worker for chapter generation

### Environment (from `.env` plus compose overrides)

| Variable | Source |
|----------|--------|
| `DJANGO_SECRET_KEY`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` | `.env` (Compose substitutes into **db** and app) |
| `DB_HOST` | `db` inside containers only (in `.env` use `localhost` for local run) |
| `CELERY_*`, `OLLAMA_*` | Fixed in compose for containers |

Defaults in `.env.example` match dev Postgres; change passwords for anything exposed

---

## Local Run (without Docker)

### 1. Virtual environment and env file

```bash
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # Linux/macOS
pip install .
pip install -e ".[dev]"   # optional: ruff
cp .env.example .env      # set DJANGO_SECRET_KEY (required; no default in settings)
```

`DJANGO_SECRET_KEY` must be set (`.env` or Docker `environment`).

### 2. PostgreSQL

```sql
CREATE DATABASE django_olama;
```

### 3. Environment variables

```bash
DB_NAME=django_olama
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=tinyllama
```

### 4. Migrations and superuser

```bash
python manage.py migrate
python manage.py create_superuser_custom --username admin --password admin
```

### 5. Ollama

```bash
ollama serve
ollama pull tinyllama
```

### 6. Redis

```bash
# Docker: docker run -d -p 6379:6379 redis
```

### 7. Run

```bash
# Terminal 1
python manage.py runserver

# Terminal 2
celery -A config worker -l info
```

---

## Formatting / lint

Ruff does lint + format (`ruff format` replaces black):

```bash
pip install -e ".[dev]"
ruff check .
ruff format .
```

---

## Project structure

```
├── config/           # Django settings, Celery
├── stories/          # Stories app (models, views, api, tasks)
├── templates/        # Templates (Bootstrap)
├── Dockerfile
├── docker-compose.yml
├── entrypoint.sh
└── pyproject.toml    # deps + ruff
```

---

## API

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/chapter/<id>/` | Chapter status, content, choices |
| POST | `/api/chapter/<id>/choose/` | Body: `{"choice": "text"}` — creates next chapter and runs `generate_chapter` |

Requires session authentication.
