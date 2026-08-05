FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

COPY requirements.txt .

RUN pip install --upgrade pip && \
    pip install -r requirements.txt

RUN useradd --create-home appuser

COPY --chown=appuser:appuser . .

USER appuser

EXPOSE 8000

ARG APP_MODULE=app:app
ENV APP_MODULE=${APP_MODULE}

CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:8000 --workers 2 --access-logfile - --error-logfile - ${APP_MODULE}"]