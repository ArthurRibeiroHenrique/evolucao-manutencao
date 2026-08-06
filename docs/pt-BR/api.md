# Referência da API (Português)

> English: [api.md](../en/api.md) · Documentação técnica: [documentacao.md](documentacao.md)

URL base através do proxy reverso: `http://localhost:8080` (altere a porta com
`NGINX_PORT`). Todas as respostas são `application/json`.

## Verificação de saúde

`GET /` — atendido pela versão padrão (`v1`).

```json
{ "status": "ok", "service": "flask-api", "version": "v1" }
```

`GET /nginx-health` é respondido pelo próprio Nginx e não chega às aplicações:

```json
{ "status": "ok", "service": "nginx" }
```

## Metadados da versão

`GET /api/v1` · `GET /api/v2`

```json
{ "version": "v2", "message": "API Flask versão 2" }
```

## Listar itens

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

`GET /api/v2/items` — acrescenta `message` e uma `description` por item:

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

## Criar um item

`POST /api/v1/items` · `POST /api/v2/items`

| Campo         | Tipo   | Obrigatório | Observações                          |
|---------------|--------|-------------|--------------------------------------|
| `name`        | string | sim         | precisa ser texto não vazio          |
| `description` | string | não         | somente na `v2`; padrão `""`         |

```bash
curl -X POST http://localhost:8080/api/v2/items \
     -H 'Content-Type: application/json' \
     -d '{"name": "Item 3", "description": "Criado pela v2"}'
```

`201 Created`:

```json
{
  "version": "v2",
  "message": "Item criado com sucesso na v2",
  "item": { "id": 3, "name": "Item 3", "description": "Criado pela v2" }
}
```

O conjunto de dados é estático e em memória: a resposta sempre devolve `id: 3` e nada é
persistido, então um `GET /items` posterior continua retornando os dois itens de
exemplo.

## Erros

| Status | Corpo | Quando ocorre |
|--------|-------|---------------|
| `400` | `{"error": "O campo 'name' é obrigatório"}` | `name` ausente, vazio, em branco ou não textual |
| `404` | `{"error": "Recurso não encontrado", "version": "<v>"}` | caminho inexistente |
| `405` | `{"error": "Método não permitido", "version": "<v>"}` | método HTTP incorreto para o caminho |

## Resumo dos endpoints

| Método | Caminho                | v1 | v2 |
|--------|------------------------|----|----|
| GET    | `/`                    | ✔  | ✔  |
| GET    | `/api/<versão>`        | ✔  | ✔  |
| GET    | `/api/<versão>/items`  | ✔  | ✔  |
| POST   | `/api/<versão>/items`  | ✔  | ✔  |

A barra final é opcional: `/api/v1/items` e `/api/v1/items/` se comportam igual.
