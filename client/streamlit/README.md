# client/streamlit — Python client

A chat page for OpsAgent in Streamlit. It is its own `uv` project and talks to
[`app/api.py`](../../app/api.py) over HTTP. It never imports the agent, so the agent can change
underneath it.

## Run

Start the API first (`cd app && uv run fastapi dev api.py`), then:

```bash
cd client/streamlit
uv sync
uv run streamlit run streamlit_app.py
```

Open <http://localhost:8501>.

## Configuration

| Variable | Meaning | Default |
| --- | --- | --- |
| `API_BASE_URL` | Where the API is | `http://localhost:8000` |

```bash
API_BASE_URL=https://your-agent.example.com uv run streamlit run streamlit_app.py
```

This variable comes from your shell or your host. The project does not read a `.env` file.

Requests come from the Streamlit server and not from the browser, so `ALLOWED_ORIGINS` on the API
does not matter here.

## Files

| File | What it does |
| --- | --- |
| [streamlit_app.py](streamlit_app.py) | The page |
| [api_client.py](api_client.py) | HTTP and server-sent events, with no Streamlit in it |
| [tests/](tests/) | Both, against a fake API |

## Tests

```bash
uv run pytest
```
