# evolucao-manutencao — Flask API with Nginx and Docker

A versioned REST API written in Python (Flask), served by Gunicorn behind an Nginx
reverse proxy and orchestrated with Docker Compose. Two API versions (`v1` and `v2`)
run side by side as independent containers and are routed by path, which makes the
project a small, working example of **software evolution and maintenance**.

Documentation: **English** — [architecture & operations](docs/en/documentation.md) ·
[API reference](docs/en/api.md) | **Português** — [arquitetura e operação](docs/pt-BR/documentacao.md) ·
[referência da API](docs/pt-BR/api.md)

## Architecture

```text
                         ┌──────────────────────────┐
 client ──> :8080 ──────>│ nginx (reverse proxy)     │
                         └───────┬──────────┬────────┘
                    /  , /api/v1 │          │ /api/v2
                         ┌───────▼───┐  ┌───▼────────┐
                         │ flask-v1  │  │ flask-v2   │
                         │ gunicorn  │  │ gunicorn   │
                         │ :8000     │  │ :8000      │
                         └───────────┘  └────────────┘
```

Both containers are built from the same image definition; the `APP_MODULE` build
argument selects which WSGI entrypoint (`app:app` or `app_v2:app`) Gunicorn serves.

## Tech stack

| Component      | Purpose                        |
|----------------|--------------------------------|
| Python 3.12    | Application language           |
| Flask 3        | Web framework                  |
| Gunicorn       | Production WSGI server         |
| Nginx 1.27     | Reverse proxy, gzip, routing   |
| Docker Compose | Service orchestration          |
| pytest / ruff  | Tests and linting              |

## Quick start

```bash
cd flask-nginx-docker
cp .env.example .env        # optional: change NGINX_PORT / WEB_CONCURRENCY
docker compose up --build -d
```

The API is then available on `http://localhost:8080`:

```bash
curl http://localhost:8080/                # health check (served by v1)
curl http://localhost:8080/api/v1/items    # v1: id + name
curl http://localhost:8080/api/v2/items    # v2: id + name + description
curl -X POST http://localhost:8080/api/v2/items \
     -H 'Content-Type: application/json' \
     -d '{"name": "Item 3", "description": "Created via v2"}'
```

Stop everything with `docker compose down`.

## Local development (without Docker)

```bash
cd flask-nginx-docker
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

python app.py        # v1 on http://localhost:8000
python app_v2.py     # v2 on http://localhost:8000

ruff check .         # lint
pytest               # tests
```

## Project layout

```text
├── README.md                   # This file (English)
├── docs/
│   ├── en/{documentation,api}.md
│   └── pt-BR/{documentacao,api}.md
├── .github/workflows/ci.yml    # Lint, tests and Docker build
└── flask-nginx-docker/
    ├── api/                    # Application package
    │   ├── __init__.py         # create_app() factory
    │   ├── items.py            # Shared sample data and validation
    │   ├── v1.py               # v1 blueprint
    │   └── v2.py               # v2 blueprint
    ├── app.py                  # WSGI entrypoint for v1
    ├── app_v2.py               # WSGI entrypoint for v2
    ├── gunicorn.conf.py        # Gunicorn tuning via environment variables
    ├── tests/test_api.py       # pytest suite covering both versions
    ├── requirements.txt        # Runtime dependencies
    ├── requirements-dev.txt    # Development dependencies
    ├── Dockerfile              # Multi-stage image, non-root, healthcheck
    ├── docker-compose.yml      # flask-v1 + flask-v2 + nginx
    ├── .env.example            # Configurable ports and workers
    └── nginx/nginx.conf        # Reverse proxy configuration
```

## License

No license file is provided; the repository is published for academic purposes.
