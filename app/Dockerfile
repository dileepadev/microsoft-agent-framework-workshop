# OpsAgent's HTTP API. Build it from this folder:
#
#   docker build -t opsagent app
#   docker run --rm -p 8000:8000 --env-file app/.env opsagent
#
# Used by Render and Azure Container Apps, and by any other host that runs
# containers.
#
# To include a provider that is an extra, name it at build time:
#   docker build --build-arg EXTRAS="--extra anthropic" -t opsagent app

FROM ghcr.io/astral-sh/uv:0.11.7 AS uv

FROM python:3.12-slim

COPY --from=uv /uv /bin/uv

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PYTHONUNBUFFERED=1 \
    PATH="/srv/.venv/bin:$PATH"

WORKDIR /srv

# Dependencies first, so that editing the code does not install them again.
ARG EXTRAS=""
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-dev --no-cache $EXTRAS

COPY *.py ./

# Conversations are the only thing the agent writes, so that is the only folder
# it may write to.
RUN useradd --system --no-create-home agent \
    && mkdir .sessions \
    && chown agent .sessions
USER agent

EXPOSE 8000

# Hosts such as Render choose the port and pass it as PORT. `exec` makes the
# server process 1, so it receives the stop signal and can close cleanly.
CMD ["sh", "-c", "exec fastapi run --port ${PORT:-8000}"]
