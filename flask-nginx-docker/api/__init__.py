"""Application factory for the versioned Flask API."""

from __future__ import annotations

from flask import Blueprint, Flask, Response, jsonify

from api import v1, v2

SERVICE_NAME = "flask-api"

_BLUEPRINTS: dict[str, Blueprint] = {
    v1.VERSION: v1.blueprint,
    v2.VERSION: v2.blueprint,
}

SUPPORTED_VERSIONS = tuple(sorted(_BLUEPRINTS))


def create_app(version: str) -> Flask:
    """Build a Flask app that serves a single API version.

    Args:
        version: API version to serve, e.g. ``"v1"`` or ``"v2"``.

    Raises:
        ValueError: if the version is unknown.
    """
    if version not in _BLUEPRINTS:
        supported = ", ".join(SUPPORTED_VERSIONS)
        raise ValueError(
            f"Unsupported API version {version!r}. Supported versions: {supported}."
        )

    app = Flask(__name__)
    app.url_map.strict_slashes = False
    app.json.sort_keys = False

    @app.get("/")
    def health() -> Response:
        return jsonify(status="ok", service=SERVICE_NAME, version=version)

    @app.errorhandler(404)
    def not_found(_error: object) -> tuple[Response, int]:
        return jsonify(error="Recurso não encontrado", version=version), 404

    @app.errorhandler(405)
    def method_not_allowed(_error: object) -> tuple[Response, int]:
        return jsonify(error="Método não permitido", version=version), 405

    app.register_blueprint(_BLUEPRINTS[version])
    return app
