"""Version 2 of the API: items also expose ``description``."""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from api.items import NEXT_ITEM_ID, items_for, read_name

VERSION = "v2"

blueprint = Blueprint(VERSION, __name__, url_prefix=f"/api/{VERSION}")


@blueprint.get("")
def info() -> object:
    return jsonify(version=VERSION, message="API Flask versão 2")


@blueprint.get("/items")
def list_items() -> object:
    return jsonify(
        version=VERSION,
        message="API versão 2 - Itens com descrição",
        items=items_for("id", "name", "description"),
    )


@blueprint.post("/items")
def create_item() -> object | tuple[object, int]:
    name, error = read_name()
    if error is not None:
        return error

    payload = request.get_json(silent=True) or {}

    return jsonify(
        version=VERSION,
        message="Item criado com sucesso na v2",
        item={
            "id": NEXT_ITEM_ID,
            "name": name,
            "description": payload.get("description", ""),
        },
    ), 201
