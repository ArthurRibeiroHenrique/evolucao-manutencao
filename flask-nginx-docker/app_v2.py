"""WSGI entrypoint for API v2 (``gunicorn app_v2:app``)."""

from api import create_app

app = create_app("v2")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
