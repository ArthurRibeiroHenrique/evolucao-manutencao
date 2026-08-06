# API reference (English)

> Português: [api.md](../pt-BR/api.md) · Technical documentation: [documentation.md](documentation.md)

Base URL through the reverse proxy: `http://localhost:8080` (change the port with
`NGINX_PORT`). All responses are `application/json`. Human-readable `message` and
`error` texts are returned in Portuguese, matching the original project.

## Health check

`GET /` — served by the default version (`v1`).

```json
{ "status": "ok", "service": "flask-api", "version": "v1" }
```

`GET /nginx-health` is answered by Nginx itself and does not touch the applications:

```json
{ "status": "ok", "service": "nginx" }
```

## Version metadata

`GET /api/v1` · `GET /api/v2`

```json
{ "version": "v2", "message": "API Flask versão 2" }
```

## List items

`GET /api/v1/items`

```json
{
  "version": "v1",
  "items": [
    { "id": 1, "name": "Item 1" },
    { "id": 2, "name": "Item 2" }
  ]
}
```

`GET /api/v2/items` — adds `message` and a `description` per item:

```json
{
  "version": "v2",
  "message": "API versão 2 - Itens com descrição",
  "items": [
    { "id": 1, "name": "Item 1", "description": "Descrição do item 1" },
    { "id": 2, "name": "Item 2", "description": "Descrição do item 2" }
  ]
}
```

## Create an item

`POST /api/v1/items` · `POST /api/v2/items`

| Field         | Type   | Required | Notes                            |
|---------------|--------|----------|----------------------------------|
| `name`        | string | yes      | must be a non-blank string       |
| `description` | string | no       | `v2` only; defaults to `""`      |

```bash
curl -X POST http://localhost:8080/api/v2/items \
     -H 'Content-Type: application/json' \
     -d '{"name": "Item 3", "description": "Created via v2"}'
```

`201 Created`:

```json
{
  "version": "v2",
  "message": "Item criado com sucesso na v2",
  "item": { "id": 3, "name": "Item 3", "description": "Created via v2" }
}
```

The dataset is static and in-memory: the response always echoes `id: 3` and nothing is
persisted, so a subsequent `GET /items` still returns the two sample items.

## Errors

| Status | Body | When |
|--------|------|------|
| `400` | `{"error": "O campo 'name' é obrigatório"}` | `name` missing, empty, blank or not a string |
| `404` | `{"error": "Recurso não encontrado", "version": "<v>"}` | unknown path |
| `405` | `{"error": "Método não permitido", "version": "<v>"}` | wrong HTTP method for the path |

## Endpoint summary

| Method | Path              | v1 | v2 |
|--------|-------------------|----|----|
| GET    | `/`               | ✔  | ✔  |
| GET    | `/api/<version>`  | ✔  | ✔  |
| GET    | `/api/<version>/items` | ✔ | ✔ |
| POST   | `/api/<version>/items` | ✔ | ✔ |

Trailing slashes are optional: `/api/v1/items` and `/api/v1/items/` behave identically.
