# app.py
from flask import Flask, jsonify, request

app = Flask(__name__)


@app.route("/", methods=["GET"])
def health():
    return jsonify(
        {
            "status": "ok",
            "service": "flask-api",
        }
    )


@app.route("/api/items", methods=["GET"])
def list_items():
    items = [
        {"id": 1, "name": "Item 1"},
        {"id": 2, "name": "Item 2"},
    ]

    return jsonify({"items": items})


@app.route("/api/items", methods=["POST"])
def create_item():
    data = request.get_json(silent=True) or {}

    if "name" not in data:
        return jsonify({"error": "O campo 'name' é obrigatório"}), 400

    return jsonify(
        {
            "message": "Item criado com sucesso",
            "item": {
                "id": 3,
                "name": data["name"],
            },
        }
    ), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)