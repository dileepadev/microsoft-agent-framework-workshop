# client — two ways to use the same agent

Both clients talk to the same [`app/api.py`](../app/api.py). Neither knows which model answers,
or that Agent Framework exists. That is *swap the surface*.

| Folder | Stack | Environment | Address |
| --- | --- | --- | --- |
| [streamlit/](streamlit/) | Python | its own `uv` project | <http://localhost:8501> |
| [web/](web/) | Vite + React | its own npm project | <http://localhost:5173> |

Pick the one you would rather read. They do the same things: hold a conversation, show the answer
as it is written, name the tools the agent used, and say what went wrong.

## Start the agent first

```bash
cd app
uv run fastapi dev api.py
```

It listens on <http://localhost:8000>, which is where both clients look by default. Each has one
setting, the address of the API, so either can use a local or a deployed agent.

## What they send

| Request | Body | Answer |
| --- | --- | --- |
| `GET /health` | | The provider and model that are answering |
| `POST /chat/stream` | `{"message": "...", "session_id": null}` | Server-sent events |

The first answer includes a `session_id`. Send it back with the next message to continue the
conversation. See [app/README.md](../app/README.md#http-api) for the whole API.
