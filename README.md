# Fayvad Intelligence

Modular intelligence platform for Fayvad applications and external integrators. See [docs/intel.md](docs/intel.md) for the full specification.

## Development (Docker app, host Postgres + host Redis)

Django and Celery run in Docker. **PostgreSQL** and **Redis** run on the host (same pattern as other Fayvad platform services).

1. Create the database on the host (e.g. `createdb intel`).
2. Host Redis must be running (`systemd` / `redis-server` on `127.0.0.1:6379`).
3. Configure `.env` (copy from `.env.example`). Redis DB indices: **8** (Celery), **9** (cache) — see [docs/PLATFORM_REDIS.md](docs/PLATFORM_REDIS.md).

```env
POSTGRES_HOST=host.docker.internal
REDIS_URL=redis://host.docker.internal:6379/9
CELERY_BROKER_URL=redis://host.docker.internal:6379/8
```

HTTP is published on **8022** (avoids `f3d` on host `:8000`). Nginx: **`https://ai.fayvad.com`** → `127.0.0.1:8022`.

Install the vhost on the server (once):

```bash
grep -q 'server_name ai.fayvad.com' /etc/nginx/sites-available/fayvad-production \
  || sudo bash -c 'cat deploy/nginx-ai-8022.conf.snippet >> /etc/nginx/sites-available/fayvad-production'
sudo nginx -t && sudo systemctl reload nginx
```

(Run from repo root; same `fayvad.com` certificate path as other vhosts.)

### TLS certificate

Nginx points at `/etc/letsencrypt/live/fayvad.com/`. If the cert is a **wildcard** (`*.fayvad.com`), `ai.fayvad.com` is already covered — only **DNS** is required.

If the cert lists **individual hostnames** (common on this server), expand it after **DNS** for `ai.fayvad.com` exists:

```bash
# nginx vhost must already be installed; then:
sudo bash deploy/certbot-expand-ai.sh
```

The script reads current SANs from the live cert, adds `ai.fayvad.com`, and runs `certbot --expand` (same pattern as geoflow/radar installers). Certbot will fail if DNS does not point here or nginx cannot serve the host on port 80/443.

```bash
make up          # http://localhost:8022/api/v1/health/
```

### Common commands

| Command | Purpose |
|---------|---------|
| `make migrate` | Run database migrations |
| `make seed` | Create dev org/workspace/app and print a one-time API key |
| `make test` | Run pytest (uses host Postgres/Redis from `.env`) |
| `make lint` | Ruff |
| `make shell` | Django shell |

## Compose services (local)

| Service | Role |
|---------|------|
| `web` | Gunicorn + Django + DRF (`8022:8000`) |
| `celery` | Background worker |

CI uses `docker-compose.ci.yml` for ephemeral Postgres and Redis; local dev does not.

## Intelligence API (MVP)

After `make seed` and `make seed-models`, set `GEMINI_API_KEY` and/or `GROQ_API_KEY` in `.env`, then restart `web`.

```bash
curl -s https://ai.fayvad.com/api/v1/intelligence/execute/ \
  -H "Authorization: Bearer fi_…" \
  -H "Content-Type: application/json" \
  -d '{"task_description":"Reply with one word: ok","input_data":{}}'
```

- `GET /api/v1/intelligence/executions/<uuid>/` — execution record (tenant-scoped)
- OpenAPI: `/api/docs/`