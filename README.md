# ClaimTrack

A small insurance claims tracker, built to practise containerising, deploying and running an application.

**Stack:** Python, FastAPI, SQLAlchemy, PostgreSQL, Docker, plain HTML and JavaScript.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open http://localhost:8000. Interactive API docs are at http://localhost:8000/docs.

## Run with Docker Compose

```bash
docker compose up -d --build
```

Starts the app and a PostgreSQL database. Claims are kept in a named volume, so they survive `docker compose down`. The password in `compose.yaml` is for local use only.

## Run the container on its own

```bash
docker build -t claimtrack:local .
docker run -d --name claimtrack -p 8000:8000 claimtrack:local
```

This uses SQLite inside the container, so claims are lost when the container is removed.

## Test

```bash
python -m pytest
```

## Configuration

| Variable | Purpose | Default |
| --- | --- | --- |
| `DATABASE_URL` | Database connection string | `sqlite:///./claimtrack.db` |

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Health check |
| GET | `/` | Web page |
| GET | `/api/claims` | List claims |
| POST | `/api/claims` | Create a claim |
| PATCH | `/api/claims/{id}` | Update a claim's status |
