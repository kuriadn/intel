# Platform Redis (policy)

**Legacy:** Existing Fayvad apps may keep their own `redis` Docker service (`auth_redis`, `comm_redis`, etc.). Do not migrate them unless explicitly planned.

**New work:** Use **host Redis** at `127.0.0.1:6379` (from Docker: `host.docker.internal:6379`). Pick a **dedicated logical DB index** (0–15) per app and document it here.

## Fayvad Intelligence

| Role | URL |
|------|-----|
| Celery broker | `redis://host.docker.internal:6379/8` |
| App cache / future use | `redis://host.docker.internal:6379/9` |

## Known host allocations (do not reuse)

| DB | App | Notes |
|----|-----|--------|
| 0 | — | Stray Celery keys; avoid for new apps |
| 1 | fvd_mail | Cache |
| 7 | fgip | Celery |

## New app checklist

1. Choose unused DB index(es); add a row to this file.
2. In `.env`: `redis://host.docker.internal:6379/N` (containers) or `redis://127.0.0.1:6379/N` (gunicorn on host).
3. Do **not** add a `redis` service to app `docker-compose.yml` unless CI-only (see `docker-compose.ci.yml`).