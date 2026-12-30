"""
API tests.

These run the real agent, tools, sessions and workflow behind the real routes.
Only the model is replaced, by a client that answers from a script.
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from agent_framework import (
    BaseChatClient,
    ChatResponse,
    ChatResponseUpdate,
    Content,
    FunctionInvocationLayer,
    ResponseStream,
)

import api
from config import ConfigError


class ScriptedClient(FunctionInvocationLayer, BaseChatClient):
    """Calls a tool when asked about 429, fails on demand, else reports what it was sent."""

    def _inner_get_response(self, *, messages, stream, options, **kwargs):
        async def updates() -> AsyncIterator[ChatResponseUpdate]:
            last = messages[-1]
            if "explode" in (last.text or ""):
                raise RuntimeError("secret-endpoint.example refused key sk-123")
            if last.role == "user" and "429" in last.text:
                call = Content.from_function_call(
                    call_id="c1", name="diagnose_error", arguments='{"error_code": "429"}'
                )
                yield ChatResponseUpdate(role="assistant", contents=[call])
                return
            users = [m.text for m in messages if m.role == "user"]
            for text in ("seen: ", " | ".join(users)):
                yield ChatResponseUpdate(role="assistant", contents=[Content.from_text(text)])

        response = ResponseStream(updates(), finalizer=ChatResponse.from_updates)
        return response if stream else response.get_final_response()


@pytest.fixture
def client(tmp_path: Path):
    with TestClient(api.create_app(ScriptedClient(), storage_dir=tmp_path, with_mcp=False)) as c:
        yield c


def events(response) -> list[tuple[str, dict]]:
    out = []
    for block in response.text.strip().split("\n\n"):
        name, data = block.split("\n")
        out.append((name.removeprefix("event: "), json.loads(data.removeprefix("data: "))))
    return out


def test_health_names_the_model_and_nothing_secret(client):
    assert client.get("/health").json() == {
        "ok": True,
        "provider": "test",
        "model": "test",
        "docs_search": False,
    }


def test_a_conversation_continues_by_id(client):
    first = client.post("/chat", json={"message": "one"}).json()
    second = client.post("/chat", json={"message": "two", "session_id": first["session_id"]}).json()
    assert second["reply"] == "seen: one | two"
    assert second["session_id"] == first["session_id"]


def test_conversations_do_not_leak_into_each_other(client):
    client.post("/chat", json={"message": "private"})
    assert client.post("/chat", json={"message": "hi"}).json()["reply"] == "seen: hi"


def test_a_conversation_survives_a_restart(tmp_path):
    def turn(message, session_id=None):
        app = api.create_app(ScriptedClient(), storage_dir=tmp_path, with_mcp=False)
        with TestClient(app) as c:
            return c.post("/chat", json={"message": message, "session_id": session_id}).json()

    first = turn("one")
    assert turn("two", first["session_id"])["reply"] == "seen: one | two"


def test_a_conversation_continues_without_a_disk():
    app = api.create_app(ScriptedClient(), storage_dir=None, with_mcp=False)
    with TestClient(app) as c:
        first = c.post("/chat", json={"message": "one"}).json()
        second = c.post("/chat", json={"message": "two", "session_id": first["session_id"]})
    assert second.json()["reply"] == "seen: one | two"


def test_stream_order(client):
    got = events(client.post("/chat/stream", json={"message": "line\nbreak"}))
    assert [name for name, _ in got] == ["session", "delta", "delta", "done"]
    assert "".join(d["text"] for n, d in got if n == "delta") == "seen: line\nbreak"


def test_stream_reports_a_tool_call_once(client):
    got = events(client.post("/chat/stream", json={"message": "error 429"}))
    assert [d["name"] for n, d in got if n == "tool"] == ["diagnose_error"]
    assert got[-1][0] == "done"


def test_a_provider_failure_is_reported_without_details(client):
    stream = client.post("/chat/stream", json={"message": "explode"})
    assert events(stream)[-1] == ("error", {"message": api.PROVIDER_FAILED})

    for path, body in (("/chat", {"message": "explode"}), ("/triage", {"query": "explode"})):
        response = client.post(path, json=body)
        assert response.status_code == 502
        assert "sk-123" not in response.text


def test_triage_runs_the_workflow(client):
    reply = client.post("/triage", json={"query": "production is down"}).json()
    assert reply == {"severity": "CRITICAL", "reply": "seen: [CRITICAL] production is down"}


@pytest.mark.parametrize(
    "body",
    [
        {"message": "   "},
        {"message": "x" * 8001},
        {"message": "hi", "session_id": "../../etc/passwd"},
        {"message": "hi", "session_id": "cli"},
    ],
)
def test_bad_requests_are_refused(client, body):
    assert client.post("/chat", json=body).status_code == 422


def test_an_unknown_id_starts_a_new_conversation(client):
    """Free hosts wipe their disk, so an old id must not become an error."""
    body = {"message": "hi", "session_id": str(uuid4())}
    assert client.post("/chat", json=body).json()["reply"] == "seen: hi"


def test_only_listed_origins_may_call(monkeypatch, tmp_path):
    monkeypatch.setenv(api.ORIGINS_VAR, "https://ops.example/, http://localhost:5173")
    app = api.create_app(ScriptedClient(), storage_dir=tmp_path, with_mcp=False)
    with TestClient(app) as c:
        ok = c.get("/health", headers={"Origin": "https://ops.example"})
        other = c.get("/health", headers={"Origin": "https://evil.example"})
    assert ok.headers["access-control-allow-origin"] == "https://ops.example"
    assert "access-control-allow-origin" not in other.headers


def test_origins_can_be_set_in_the_env_file(monkeypatch, tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("ALLOWED_ORIGINS=https://from-file.example\n")
    monkeypatch.setattr("config.ENV_FILE", env_file)
    monkeypatch.setenv(api.ORIGINS_VAR, "")  # restored afterwards
    monkeypatch.delenv(api.ORIGINS_VAR)
    app = api.create_app(ScriptedClient(), storage_dir=tmp_path, with_mcp=False)
    with TestClient(app) as c:
        reply = c.get("/health", headers={"Origin": "https://from-file.example"})
    assert reply.headers["access-control-allow-origin"] == "https://from-file.example"


def test_missing_configuration_stops_the_server(monkeypatch, tmp_path):
    monkeypatch.setattr("config.ENV_FILE", tmp_path / "none")
    with pytest.raises(ConfigError, match="LLM_PROVIDER"), TestClient(api.create_app()):
        pass


def test_starts_without_microsoft_learn(tmp_path, monkeypatch):
    """The Learn server is somebody else's uptime."""
    from agent_framework import MCPStreamableHTTPTool
    from agent_framework.exceptions import ToolException

    async def unreachable(self, **kwargs):
        raise ToolException("offline")

    monkeypatch.setattr(MCPStreamableHTTPTool, "connect", unreachable)
    with TestClient(api.create_app(ScriptedClient(), storage_dir=tmp_path)) as c:
        assert c.get("/health").json()["docs_search"] is False
        assert c.post("/chat", json={"message": "hi"}).status_code == 200
