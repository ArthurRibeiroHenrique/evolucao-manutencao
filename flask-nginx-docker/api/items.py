"""Shared sample data and request helpers used by every API version."""

from __future__ import annotations

from typing import Any

from flask import jsonify, request

NEXT_ITEM_ID = 3

ITEMS: tuple[dict[str, Any], ...] = (
    {"id": 1, "name": "Item 1", "description": "Descrição do item 1"},
    {"id": 2, "name": "Item 2", "description": "Descrição do item 2"},
)


def items_for(*fields: str) -> list[dict[str, Any]]:
    """Project the sample items onto the given fields."""
    return [{field: item[field] for field in fields} for item in ITEMS]


def read_name() -> tuple[str | None, tuple[object, int] | None]:
    """Read and validate the required ``name`` field of a JSON payload.

    Returns a ``(name, error_response)`` pair in which exactly one side is set.
    """
    payload = request.get_json(silent=True) or {}
    name = payload.get("name")

    if not isinstance(name, str) or not name.strip():
        return None, (jsonify(error="O campo 'name' é obrigatório"), 400)

    return name, None
