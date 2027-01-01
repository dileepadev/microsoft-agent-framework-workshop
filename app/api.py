"""
The HTTP surface — one agent, reachable by any client.

The command line was one way to reach OpsAgent. This is another, and nothing in
`agent.py` changed to allow it. Both clients under `client/` talk to the four
routes below, and so would a Teams bot or a mobile app:

    GET  /health        which provider and model is answering
    POST /chat          one turn, answered in one piece
    POST /chat/stream   one turn, streamed as server-sent events
    POST /triage        the workflow from workflow.py

Run it with the FastAPI CLI:

    uv run fastapi dev api.py     while developing
    uv run fastapi run api.py     to serve

A conversation is a session id. Leave it out to start one, send back the id you
were given to continue. The id is a random UUID because it is the only thing
protecting a conversation: whoever holds it can read on from there. There is no
sign-in here, so put one in front before real users arrive.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Any
from uuid import UUID, uuid4
from weakref import WeakValueDictionary

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, StringConstraints

from agent_framework.exceptions import ToolException

from agent import create_ops_agent
from config import Settings, load_env
from memory import DEFAULT_STORAGE_DIR, create_session_store, resume_session, save_session
from providers import create_chat_client
from workflow import build_triage_workflow, classify_severity

logger = logging.getLogger("opsagent.api")

#: Which browser origins may call this API, comma separated. It belongs to this
#: surface and not to the model, so it is not a fifth LLM_* variable.
ORIGINS_VAR = "ALLOWED_ORIGINS"
DEFAULT_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"

#: Shown to callers when the provider fails. The real error can carry endpoint
#: names or parts of a request, so it goes to the server log instead.
PROVIDER_FAILED = "The model provider returned an error. The server log has the details."

# Long enough for a pasted stack trace. Every character is paid for by whoever
# owns the key, so there has to be some limit.
Prompt = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=8000)]


class ChatRequest(BaseModel):
    message: Prompt
    session_id: UUID | None = None


class ChatReply(BaseModel):
    session_id: UUID
    reply: str


class TriageRequest(BaseModel):
    query: Prompt


class TriageReply(BaseModel):
    severity: str
    reply: str


class Health(BaseModel):
    ok: bool
    provider: str
    model: str
    docs_search: bool


def allowed_origins() -> list[str]:
    """The browser origins from the environment, without trailing slashes."""
    raw = os.getenv(ORIGINS_VAR) or DEFAULT_ORIGINS
    return [origin.strip().rstrip("/") for origin in raw.split(",") if origin.strip()]


def sse(event: str, **data: Any) -> str:
    """One server-sent event. JSON keeps newlines in the text from ending it early."""
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


def create_app(
    client: Any | None = None,
    *,
    storage_dir: Path | str | None = DEFAULT_STORAGE_DIR,
    with_mcp: bool = True,
) -> FastAPI:
    """
    Build the API.

    Args:
        client: A chat client. Defaults to whatever `LLM_PROVIDER` selects.
        storage_dir: Where conversations are kept. Hosts with a read-only
            application folder need to point this somewhere writable.
        with_mcp: Attach the Microsoft Learn server.
    """

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        # Everything that can be misconfigured is built here, so a missing key
        # stops the server from starting instead of failing the first request.
        settings = Settings.from_env() if client is None else Settings("test", model="test")
        chat_client = client or create_chat_client(settings)
        store = create_session_store(storage_dir)

        def build(mcp: bool) -> Any:
            return create_ops_agent(chat_client, with_mcp=mcp, storage_dir=storage_dir)

        docs_search = with_mcp
        agent = build(with_mcp)
        try:
            await agent.__aenter__()
        except ToolException:
            # Documentation search is useful, not essential. An outage at
            # Microsoft Learn should not take the whole agent down.
            logger.warning("Microsoft Learn is unreachable; continuing without it", exc_info=True)
            docs_search = False
            agent = build(False)
            await agent.__aenter__()

        app.state.agent = agent
        app.state.chat_client = chat_client
        app.state.store = store
        app.state.health = Health(
            ok=True, provider=settings.provider, model=settings.model or "", docs_search=docs_search
        )
        try:
            yield
        finally:
            await agent.__aexit__(None, None, None)

    # Allowed origins are needed now, before `lifespan` reads the settings.
    load_env()

    app = FastAPI(title="OpsAgent", version="1.0.1", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins(),
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    # Two turns at once on one conversation would each load the same state and
    # the last to finish would erase the other. Entries vanish when unused.
    locks: WeakValueDictionary[str, asyncio.Lock] = WeakValueDictionary()

    # Only used when nothing is written to disk. Lives as long as the process.
    live_sessions: dict[str, Any] = {}

    async def run_turn(state: Any, session_id: str, message: str) -> AsyncIterator[Any]:
        """Run one turn, yielding updates. The session is saved once it finishes."""
        lock = locks.setdefault(session_id, asyncio.Lock())
        async with lock:
            session = await resume_session(state.agent, state.store, session_id)
            if state.store is None:
                # Nothing on disk, so keep the live session for the next turn.
                session = live_sessions.setdefault(session_id, session)
            async for update in state.agent.run(message, stream=True, session=session):
                yield update
            await save_session(state.store, session)

    @app.get("/health")
    async def health(request: Request) -> Health:
        """Is it up, and which model is answering? Never includes the key."""
        return request.app.state.health

    @app.post("/chat")
    async def chat(body: ChatRequest, request: Request) -> ChatReply:
        """One turn, answered in one piece."""
        session_id = body.session_id or uuid4()
        parts: list[str] = []
        try:
            async for update in run_turn(request.app.state, str(session_id), body.message):
                parts.append(update.text or "")
        except Exception as error:
            logger.exception("Turn failed")
            raise HTTPException(502, PROVIDER_FAILED) from error
        return ChatReply(session_id=session_id, reply="".join(parts))

    @app.post("/chat/stream")
    async def chat_stream(body: ChatRequest, request: Request) -> StreamingResponse:
        """
        One turn, as server-sent events.

        `session` comes first with the id to send next time, then any number of
        `tool` and `delta`, and finally exactly one `done` or `error`.
        """
        session_id = str(body.session_id or uuid4())

        async def events() -> AsyncIterator[str]:
            yield sse("session", session_id=session_id)
            # Some providers send one tool call in many pieces; report it once.
            seen: set[str] = set()
            try:
                async for update in run_turn(request.app.state, session_id, body.message):
                    for content in update.contents:
                        if content.type == "function_call" and content.name:
                            key = content.call_id or content.name
                            if key not in seen:
                                seen.add(key)
                                yield sse("tool", name=content.name)
                    if update.text:
                        yield sse("delta", text=update.text)
            except Exception:
                # The 200 has already been sent, so the failure is an event too.
                logger.exception("Turn failed")
                yield sse("error", message=PROVIDER_FAILED)
                return
            yield sse("done")

        return StreamingResponse(
            events(),
            media_type="text/event-stream",
            # Without the second header, nginx-style proxies hold the answer
            # back and deliver it all at once.
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    @app.post("/triage")
    async def triage(body: TriageRequest, request: Request) -> TriageReply:
        """Run the triage workflow. Each call is independent and has no memory."""
        try:
            result = await build_triage_workflow(request.app.state.chat_client).run(body.query)
        except Exception as error:
            logger.exception("Triage failed")
            raise HTTPException(502, PROVIDER_FAILED) from error
        return TriageReply(
            severity=classify_severity(body.query), reply="".join(result.get_outputs())
        )

    return app


app = create_app()
