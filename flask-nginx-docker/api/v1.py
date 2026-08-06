"""Version 1 of the API: items expose only ``id`` and ``name``."""

from __future__ import annotations

from flask import Blueprint, jsonify

from api.items import NEXT_ITEM_ID, items_for, read_name

VERSION = "v1"

blueprint = Blueprint(VERSION, __name__, url_prefix=f"/api/{VERSION}")


@blueprint.get("")
def info() -> object:
    return jsonify(version=VERSION, message="API Flask versão 1")


@blueprint.get("/items")
def list_items() -> object:
    return jsonify(version=VERSION, items=items_for("id", "name"))


@blueprint.post("/items")
def create_item() -> object | tuple[object, int]:
    name, error = read_name()
    if error is not None:
        return error

    return jsonify(
        version=VERSION,
        message="Item criado com sucesso",
        item={"id": NEXT_ITEM_ID, "name": name},
    ), 201
