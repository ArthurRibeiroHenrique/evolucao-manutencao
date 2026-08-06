# Documentação técnica (Português)

> English: [documentation.md](../en/documentation.md) · Referência da API: [api.md](api.md)

## 1. Objetivo

O projeto demonstra como evoluir e manter uma API REST sem quebrar clientes existentes:
a versão `v1` preserva o contrato original enquanto a versão `v2` acrescenta novos
campos, e ambas são servidas ao mesmo tempo por trás de um único ponto de entrada
(Nginx).

## 2. Componentes

| Serviço    | Contêiner        | Imagem              | Exposição                          |
|------------|------------------|---------------------|------------------------------------|
| `flask-v1` | `flask_api_v1`   | `flask-api:v1`      | interna `8000`                     |
| `flask-v2` | `flask_api_v2`   | `flask-api:v2`      | interna `8000`                     |
| `nginx`    | `nginx_proxy`    | `nginx:1.27-alpine` | host `${NGINX_PORT:-8080}` → `80`  |

Apenas o Nginx publica porta no host; os contêineres Flask são acessíveis somente
através da rede bridge privada `api`.

## 3. Arquitetura da aplicação

A aplicação é um pacote (`api/`) construído em torno de uma fábrica:

```python
from api import create_app

app = create_app("v1")   # app.py       → gunicorn app:app
app = create_app("v2")   # app_v2.py    → gunicorn app_v2:app
```

A função `create_app(version)`:

- registra o blueprint da versão solicitada (`api/v1.py` ou `api/v2.py`);
- adiciona o endpoint de saúde compartilhado `GET /`;
- devolve JSON (e não HTML) nos erros `404` e `405`;
- aceita URLs com ou sem barra final (`strict_slashes = False`);
- lança `ValueError` para versão desconhecida, falhando imediatamente na inicialização.

Os dados de exemplo e a validação do campo `name` ficam em `api/items.py`, de modo que
as duas versões compartilham uma única fonte de verdade. `items_for("id", "name")`
projeta os registros compartilhados nos campos que cada versão pode expor — essa é a
única diferença entre os itens da `v1` e da `v2`.

### Como adicionar uma versão `v3`

1. Crie `api/v3.py` com a constante `VERSION` e um `blueprint`.
2. Registre-o em `_BLUEPRINTS`, dentro de `api/__init__.py`.
3. Crie `app_v3.py` com `app = create_app("v3")`.
4. Adicione o serviço `flask-v3` (argumento de build `APP_MODULE: "app_v3:app"`) no
   `docker-compose.yml`, além de um `upstream` e de um `location /api/v3` no
   `nginx/nginx.conf`.

A suíte de testes é parametrizada por `SUPPORTED_VERSIONS`, portanto o comportamento
comum passa a ser verificado automaticamente para a nova versão.

## 4. Imagem do contêiner

O `Dockerfile` usa build em dois estágios:

1. **builder** — cria um virtualenv em `/opt/venv` e instala o `requirements.txt`.
2. **runtime** — copia apenas o virtualenv e os arquivos da aplicação, executa com o
   usuário sem privilégios `appuser` (uid `10001`) e declara um `HEALTHCHECK`.

Como as dependências são instaladas em uma camada que depende somente do
`requirements.txt`, mudanças no código são reconstruídas em segundos. Ferramentas de
build e caches do pip permanecem no estágio builder e não chegam à imagem final.

## 5. Gunicorn

O arquivo `gunicorn.conf.py` substitui as flags na linha de comando e lê todas as
configurações do ambiente, com padrões seguros:

| Variável                | Padrão                  | Significado                  |
|-------------------------|-------------------------|------------------------------|
| `WEB_CONCURRENCY`       | `min(4, 2 × CPU + 1)`   | processos worker             |
| `GUNICORN_THREADS`      | `2`                     | threads por worker           |
| `GUNICORN_TIMEOUT`      | `30`                    | tempo limite da requisição (s) |
| `GUNICORN_KEEPALIVE`    | `5`                     | keep-alive (s)               |
| `GUNICORN_MAX_REQUESTS` | `1000`                  | reciclagem de workers        |
| `GUNICORN_LOG_LEVEL`    | `info`                  | nível de log                 |

O `docker-compose.yml` define `WEB_CONCURRENCY` (padrão `2`) em cada serviço Flask.

## 6. Proxy reverso

O `nginx/nginx.conf` declara um `upstream` por versão com `keepalive 16`, reaproveitando
as conexões com o Gunicorn em vez de reabri-las a cada requisição. Os cabeçalhos de
proxy e os tempos limite são declarados uma única vez no nível `server` e herdados por
todos os `location`.

Roteamento:

| Prefixo de caminho | Upstream                         |
|--------------------|----------------------------------|
| `/api/v1`          | `flask_v1`                       |
| `/api/v2`          | `flask_v2`                       |
| `/nginx-health`    | respondido pelo próprio Nginx    |
| demais caminhos    | `flask_v1` (versão padrão)       |

O `gzip` está habilitado para respostas `application/json` maiores que 256 bytes.

## 7. Operação

```bash
docker compose up --build -d     # iniciar
docker compose ps                # status e saúde
docker compose logs -f nginx     # acompanhar logs do proxy
docker compose restart nginx     # recarregar após editar o nginx.conf
docker compose down              # parar e remover
```

O Nginx aguarda que os dois serviços Flask reportem `service_healthy`, de modo que a
pilha nunca roteia para uma aplicação que ainda não está pronta.

## 8. Testes, lint e CI

```bash
pip install -r requirements-dev.txt
ruff check .
pytest
```

A suíte executa todas as verificações comuns nas duas versões e cobre o endpoint de
saúde, a listagem e a criação de itens, os erros de validação, as barras finais e os
handlers de erro em JSON. O `.github/workflows/ci.yml` roda `ruff` e `pytest` no Python
3.12 e, em um job paralelo, o `docker compose build`.

## 9. Solução de problemas

| Sintoma | Causa provável e correção |
|---------|---------------------------|
| `port is already allocated` | Outro processo usa a `8080`; defina `NGINX_PORT` no `.env`. |
| `502 Bad Gateway` | Um contêiner Flask está sem saúde: veja `docker compose logs flask-v1`. |
| Alteração no `nginx.conf` sem efeito | O arquivo é montado por bind; rode `docker compose restart nginx`. |
| `ModuleNotFoundError: api` ao rodar o pytest | Execute a partir de `flask-nginx-docker/`, para que `pythonpath = ["."]` valha. |
