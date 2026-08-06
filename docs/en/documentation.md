# Technical documentation (English)

> Português: [documentacao.md](../pt-BR/documentacao.md) · API reference: [api.md](api.md)

## 1. Purpose

The project demonstrates how to evolve and maintain a REST API without breaking
existing clients: version `v1` keeps its original contract while version `v2` adds new
fields, and both are served at the same time behind a single entrypoint (Nginx).

## 2. Components

| Service    | Container        | Image           | Exposure                    |
|------------|------------------|-----------------|-----------------------------|
| `flask-v1` | `flask_api_v1`   | `flask-api:v1`  | internal `8000`             |
| `flask-v2` | `flask_api_v2`   | `flask-api:v2`  | internal `8000`             |
| `nginx`    | `nginx_proxy`    | `nginx:1.27-alpine` | host `${NGINX_PORT:-8080}` → `80` |

Only Nginx publishes a host port; the Flask containers are reachable exclusively
through the private `api` bridge network.

## 3. Application design

The application is a package (`api/`) built around a factory:

```python
from api import create_app

app = create_app("v1")   # app.py       → gunicorn app:app
app = create_app("v2")   # app_v2.py    → gunicorn app_v2:app
```

`create_app(version)`:

- registers the blueprint of the requested version (`api/v1.py` or `api/v2.py`);
- adds the shared `GET /` health endpoint;
- returns JSON (not HTML) for `404` and `405` errors;
- accepts URLs with or without a trailing slash (`strict_slashes = False`);
- raises `ValueError` for an unknown version, which fails fast at startup.

Sample data and the `name` validation live in `api/items.py`, so both versions share a
single source of truth. `items_for("id", "name")` projects the shared records onto the
fields a given version is allowed to expose — that is the only difference between the
`v1` and `v2` item payloads.

### Adding a version `v3`

1. Create `api/v3.py` with a `VERSION` constant and a `blueprint`.
2. Register it in `_BLUEPRINTS` inside `api/__init__.py`.
3. Add `app_v3.py` with `app = create_app("v3")`.
4. Add a `flask-v3` service (build arg `APP_MODULE: "app_v3:app"`) to
   `docker-compose.yml` and an `upstream` plus `location /api/v3` to `nginx/nginx.conf`.

The pytest suite is parameterized over `SUPPORTED_VERSIONS`, so shared behaviour is
covered automatically for the new version.

## 4. Container image

`Dockerfile` uses a two-stage build:

1. **builder** — creates a virtualenv in `/opt/venv` and installs `requirements.txt`.
2. **runtime** — copies only the virtualenv and the application files, runs as the
   non-root user `appuser` (uid `10001`) and declares a `HEALTHCHECK`.

Because dependencies are installed in a layer that only depends on
`requirements.txt`, code changes rebuild in seconds. Build tooling and pip caches stay
in the builder stage and never reach the final image.

## 5. Gunicorn

`gunicorn.conf.py` replaces inline CLI flags and reads every setting from the
environment, with safe defaults:

| Variable            | Default                          | Meaning                    |
|---------------------|----------------------------------|----------------------------|
| `WEB_CONCURRENCY`   | `min(4, 2 × CPU + 1)`            | worker processes           |
| `GUNICORN_THREADS`  | `2`                              | threads per worker         |
| `GUNICORN_TIMEOUT`  | `30`                             | request timeout (s)        |
| `GUNICORN_KEEPALIVE`| `5`                              | keep-alive (s)             |
| `GUNICORN_MAX_REQUESTS` | `1000`                       | recycle workers            |
| `GUNICORN_LOG_LEVEL`| `info`                           | log verbosity              |

`docker-compose.yml` sets `WEB_CONCURRENCY` (default `2`) per Flask service.

## 6. Reverse proxy

`nginx/nginx.conf` declares one `upstream` per version with `keepalive 16`, so
connections to Gunicorn are reused instead of re-opened on every request. Proxy headers
and timeouts are declared once at `server` level and inherited by all locations.

Routing:

| Path prefix   | Upstream    |
|---------------|-------------|
| `/api/v1`     | `flask_v1`  |
| `/api/v2`     | `flask_v2`  |
| `/nginx-health` | answered by Nginx itself |
| everything else | `flask_v1` (default version) |

`gzip` is enabled for `application/json` responses larger than 256 bytes.

## 7. Operations

```bash
docker compose up --build -d     # start
docker compose ps                # status and health
docker compose logs -f nginx     # follow proxy logs
docker compose restart nginx     # reload after editing nginx.conf
docker compose down              # stop and remove
```

Nginx waits for both Flask services to report `service_healthy`, so the stack never
starts routing to an application that is not ready.

## 8. Tests, lint and CI

```bash
pip install -r requirements-dev.txt
ruff check .
pytest
```

The suite runs every shared assertion against both versions and covers the health
endpoint, item listing and creation, validation errors, trailing slashes and the JSON
error handlers. `.github/workflows/ci.yml` runs `ruff` and `pytest` on Python 3.12 and,
in a parallel job, `docker compose build`.

## 9. Troubleshooting

| Symptom | Likely cause and fix |
|---------|----------------------|
| `port is already allocated` | Another process uses `8080`; set `NGINX_PORT` in `.env`. |
| `502 Bad Gateway` | A Flask container is unhealthy: check `docker compose logs flask-v1`. |
| `nginx.conf` change has no effect | The file is bind-mounted; run `docker compose restart nginx`. |
| `ModuleNotFoundError: api` when running pytest | Run it from `flask-nginx-docker/` so `pythonpath = ["."]` applies. |
