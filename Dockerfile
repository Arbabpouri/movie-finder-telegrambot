FROM python:3.13-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

ENV UV_COMPILE_BYTE_CODE=1
ENV UV_LINK_MODE=copy
ENV UV_SYSTEM_PYTHON=0
ENV PATH="/app/.venv/bin:/bin:${PATH}"

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --no-editable

COPY . .

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-editable

FROM python:3.13-slim

RUN groupadd -r app && useradd -r -g app -m -d /home/app app

WORKDIR /app

ENV SESSION_PATH=/app/sessions
ENV PATH="/app/.venv/bin:/usr/local/bin:/usr/bin:/bin:${PATH}"

RUN mkdir -p "$SESSION_PATH" && chown -R app:app "$SESSION_PATH"

COPY --from=builder /usr/local/bin/uv /usr/local/bin/uv
COPY --from=builder /usr/local/bin/uvx /usr/local/bin/uvx
COPY --from=builder --chown=app:app /app /app/

USER app

CMD ["uv", "run", "main.py"]