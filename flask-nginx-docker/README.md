# Flask API com Nginx e Docker

API REST em Python (Flask) servida via Gunicorn atrás de um proxy reverso Nginx,
orquestrada com Docker Compose.

## Tecnologias

| Componente    | Descrição                          |
|---------------|------------------------------------|
| Python 3.12   | Linguagem da aplicação             |
| Flask         | Framework web                      |
| Gunicorn      | Servidor WSGI para produção        |
| Nginx         | Proxy reverso                      |
| Docker        | Containerização                    |
| Docker Compose| Orquestração dos serviços          |

## Estrutura do projeto

```text
├── app.py                 # Aplicação Flask
├── requirements.txt       # Dependências Python
├── Dockerfile             # Imagem da API Flask
├── .dockerignore          # Arquivos ignorados no build
├── docker-compose.yml     # Orquestração dos serviços
├── README.md              # Este arquivo
├── docs/
│   └── API.md             # Documentação da API
└── nginx/
    └── nginx.conf         # Configuração do proxy reverso