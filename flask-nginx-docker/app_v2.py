from flask import Flask, jsonify, request

app = Flask(__name__)


@app.route("/", methods=["GET"])
def health():
    return jsonify(
        {
            "status": "ok",
            "service": "flask-api",
            "version": "v2",
        }
    )


@app.route("/api/v2", methods=["GET"])
def api_v2_info():
    return jsonify(
        {
            "version": "v2",
            "message": "API Flask versão 2",
        }
    )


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

    return jsonify(
        {
            "version": "v2",
            "message": "API versão 2 - Itens com descrição",
            "items": items,
        }
    )


@app.route("/api/v2/items", methods=["POST"])
def create_item():
    data = request.get_json(silent=True) or {}

    if "name" not in data:
        return jsonify({"error": "O campo 'name' é obrigatório"}), 400

    return jsonify(
        {
            "version": "v2",
            "message": "Item criado com sucesso na v2",
            "item": {
                "id": 3,
                "name": data["name"],
                "description": data.get("description", ""),
            },
        }
    ), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)