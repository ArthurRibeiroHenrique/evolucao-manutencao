from pathlib import Path

# Criar diretório nginx
nginx_dir = Path("nginx")
nginx_dir.mkdir(exist_ok=True)

# app.py
app_v1 = '''from flask import Flask, jsonify, request

app = Flask(__name__)


@app.route("/", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "service": "flask-api",
        "version": "v1",
    })


@app.route("/api/v1", methods=["GET"])
def api_v1_info():
    return jsonify({
        "version": "v1",
        "message": "API Flask versão 1",
    })


@app.route("/api/v1/items", methods=["GET"])
def list_items():
    items = [
        {"id": 1, "name": "Item 1"},
        {"id": 2, "name": "Item 2"},
    ]

    return jsonify({
        "version": "v1",
        "items": items,
    })


@app.route("/api/v1/items", methods=["POST"])
def create_item():
    data = request.get_json(silent=True) or {}

    if "name" not in data:
        return jsonify({"error": "O campo 'name' é obrigatório"}), 400

    return jsonify({
        "version": "v1",
        "message": "Item criado com sucesso",
        "item": {
            "id": 3,
            "name": data["name"],
        },
    }), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
'''

# app_v2.py
app_v2 = '''from flask import Flask, jsonify, request

app = Flask(__name__)


@app.route("/", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "service": "flask-api",
        "version": "v2",
    })


@app.route("/api/v2", methods=["GET"])
def api_v2_info():
    return jsonify({
        "version": "v2",
        "message": "API Flask versão 2",
    })


@app.route("/api/v2/items", methods=["GET"])
def list_items():
    items = [
        {
            "id": 1,
            "name": "Item 1",
            "description": "Descrição do item 1",
        },
        {
            "id": 2,
            "name": "Item 2",
            "description": "Descrição do item 2",
        },
    ]

    return jsonify({
        "version": "v2",
        "message": "API versão 2 - Itens com descrição",
        "items": items,
    })


@app.route("/api/v2/items", methods=["POST"])
def create_item():
    data = request.get_json(silent=True) or {}

    if "name" not in data:
        return jsonify({"error": "O campo 'name' é obrigatório"}), 400

    return jsonify({
        "version": "v2",
        "message": "Item criado com sucesso na v2",
        "item": {
            "id": 3,
            "name": data["name"],
            "description": data.get("description", ""),
        },
    }), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
'''

# nginx.conf
nginx_conf = '''upstream flask_v1 {
    server flask-v1:8000;
}

upstream flask_v2 {
    server flask-v2:8000;
}

server {
    listen 80;
    server_name _;

    client_max_body_size 10m;

    location / {
        proxy_pass http://flask_v1;

        proxy_http_version 1.1;

        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header Connection "";

        proxy_redirect off;
    }

    location /api/v1/ {
        proxy_pass http://flask_v1;

        proxy_http_version 1.1;

        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header Connection "";

        proxy_redirect off;
    }

    location /api/v2/ {
        proxy_pass http://flask_v2;

        proxy_http_version 1.1;

        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header Connection "";

        proxy_redirect off;
    }
}
'''

# Escrever os arquivos
Path("app.py").write_text(app_v1, encoding="utf-8")
Path("app_v2.py").write_text(app_v2, encoding="utf-8")
Path("nginx/nginx.conf").write_text(nginx_conf, encoding="utf-8")

print("Arquivos criados com sucesso!")
print("- app.py")
print("- app_v2.py")
print("- nginx/nginx.conf")