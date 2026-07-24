FROM python:3.13-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

ENV UV_COMPILE_BYTE_CODE=1
ENV UV_LINK_MODE=copy
ENV UV_SYSTEM_PYTHON=0

RUN --mount=type=cache,target=/root/.chache/uv \
    --mount=type=bin,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --no-editable

COPY . .

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-editable

FROM python:3.13-slim

RUN groupadd -r app && useradd -r -g app -m -d /home/app app

WORKDIR /app

RUN mkdir -p "$SESSION_PATH" && chown -R app:app "$SESSION_PATH"

COPY --from=builder --chown=app:app /app /app/

ENV I18N_PATH=/app/locales
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH="/app"

EXPOSE 8000
USER app

CMD ["uv run bot/main.py"]
