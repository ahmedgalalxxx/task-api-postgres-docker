# Task API on Postgres + Docker Compose (A3 — Containerize your stack)

A small tasks CRUD API (FastAPI) that stores data in **Postgres**, started together with its database by one command.

> **Transparency:** this project was written with Claude (AI assistant) at the intern's request. Where something was **not** run, this README says so.

## Run it

```bash
cp .env.example .env        # then edit the password
docker compose up --build   # starts Postgres (with a named volume) + the API
curl http://localhost:8000/tasks
```

Interactive docs: http://localhost:8000/docs

| Method | Path | Success | Errors |
|---|---|---|---|
| GET | `/` , `/health` | 200 | |
| GET | `/tasks` | 200 | |
| GET | `/tasks/{id}` | 200 | 404 |
| POST | `/tasks` | 201 | 400 (missing/empty title) |
| PUT | `/tasks/{id}` | 200 | 400, 404 |
| DELETE | `/tasks/{id}` | 204 | 404 |

## How it is organised

```
app/repository.py     the storage interface (a Protocol)
app/memory_repo.py    old in-memory implementation
app/postgres_repo.py  new Postgres implementation (plain SQL, psycopg 3)
app/service.py        validation + business rules (no HTTP, no SQL)
app/main.py           routes; build_repository() picks the storage
db/init.sql           creates the table and seeds 3 tasks only if it is empty
docker-compose.yml    db (postgres:16 + volume + healthcheck) and app
```

**The swap, honestly:** `service.py` and the routes depend only on the `TaskRepository` interface, so they contain no SQL and no storage-specific code. The choice of storage lives in one function, `build_repository()` in `app/main.py`: Postgres when `DATABASE_URL` is set, in-memory when it is not. This repo was written fresh with that layering rather than converted commit by commit from an earlier in-memory version, so I am not claiming a before/after diff of the routes.

## Configuration

`.env` is gitignored; `.env.example` is committed. Inside Compose the app connects to host `db` (the service name); on your own machine use `localhost`.

## Persistence — what was and was not verified

**Verified (real run):** the API code against a real **Postgres 16** server, using `db/init.sql`.
I created a task, then restarted (1) only the API process and (2) the Postgres server itself; the rows were still there each time.
`init.sql` was also applied twice: the second run inserted 0 rows, so seeding happens only on an empty table.

**Not verified:** `docker compose up`, the `Dockerfile` and the named volume were **not executed** — the environment this was built in had the Docker CLI but no running Docker daemon.
To check it yourself (this is the persistence proof for the container version):

```bash
docker compose up -d --build
curl -X POST localhost:8000/tasks -H 'Content-Type: application/json' -d '{"title":"still here?"}'
docker compose restart            # restarts app AND db containers
curl localhost:8000/tasks         # the new task is still listed
docker compose down && docker compose up -d   # volume pgdata survives; 'down -v' would delete it
curl localhost:8000/tasks
```

## Captured output (run against the real Postgres)

```
$ curl -i -X POST /tasks -d {"title":"Survive a restart"}
HTTP/1.1 201 Created
date: Fri, 11 Dec 2026 06:55:29 GMT
server: uvicorn
content-length: 49
content-type: application/json

{"id":4,"title":"Survive a restart","done":false}

$ curl -i /tasks/99
HTTP/1.1 404 Not Found
date: Fri, 11 Dec 2026 06:55:29 GMT
server: uvicorn
content-length: 29
content-type: application/json

{"error":"Task 99 not found"}

$ curl -i -X POST /tasks -d {}
HTTP/1.1 400 Bad Request
date: Fri, 11 Dec 2026 06:55:29 GMT
server: uvicorn
content-length: 60
content-type: application/json

{"error":"title is required and must be a non-empty string"}
```

Stretch goals (Redis, EXPLAIN ANALYZE) were not attempted.
