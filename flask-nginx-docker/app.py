"""WSGI entrypoint for API v1 (``gunicorn app:app``)."""

from api import create_app

app = create_app("v1")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
