"""The client against a fake API: first the HTTP layer, then the page itself."""

from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest
from streamlit.testing.v1 import AppTest

import api_client
from api_client import ApiError, health, parse_events, stream_chat

APP = str(Path(__file__).resolve().parents[1] / "streamlit_app.py")
SESSION = "0f8fad5b-d9cb-469f-a165-70867728950e"


def sse(*events: tuple[str, dict]) -> str:
    return "".join(f"event: {name}\ndata: {json.dumps(data)}\n\n" for name, data in events)


ANSWER = sse(
    ("session", {"session_id": SESSION}),
    ("tool", {"name": "diagnose_error"}),
    ("delta", {"text": "Back "}),
    ("delta", {"text": "off."}),
    ("done", {}),
)


def fake(stream: str = ANSWER, status: int = 200, seen: list | None = None) -> httpx.Client:
    def handle(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/health":
            body = {"ok": True, "provider": "ollama", "model": "m", "docs_search": True}
            return httpx.Response(200, json=body)
        if seen is not None:
            seen.append(json.loads(request.content))
        return httpx.Response(status, text=stream)

    return httpx.Client(base_url="http://api", transport=httpx.MockTransport(handle))


def test_parses_events_and_keeps_newlines():
    assert list(parse_events(['event: delta', 'data: {"text": "a\\nb"}', ""])) == [
        ("delta", {"text": "a\nb"})
    ]


@pytest.mark.parametrize(
    ("client", "message"),
    [
        (fake(sse(("error", {"message": "provider down"}))), "provider down"),
        (fake(sse(("delta", {"text": "half"}))), "before it was complete"),
        (fake(status=422), "refused"),
        (fake(status=503), "Lost the connection"),
    ],
)
def test_every_failure_becomes_an_api_error(client, message):
    with pytest.raises(ApiError, match=message):
        list(stream_chat(client, "hi", None))


def test_an_unreachable_api_names_the_address():
    def refuse(request):
        raise httpx.ConnectError("refused")

    client = httpx.Client(base_url="http://api", transport=httpx.MockTransport(refuse))
    with pytest.raises(ApiError, match="http://api"):
        health(client)


def test_page_holds_a_conversation(monkeypatch):
    seen: list[dict] = []
    monkeypatch.setattr(api_client, "connect", lambda: fake(seen=seen))
    page = AppTest.from_file(APP, default_timeout=20).run()
    assert not page.exception
    assert "ollama" in page.success[0].value

    page.chat_input[0].set_value("error 429").run()
    page.chat_input[0].set_value("and then?").run()
    assert not page.exception
    assert [m.name for m in page.chat_message] == ["user", "assistant"] * 2
    assert "Back off." in page.chat_message[1].markdown[0].value
    # The second turn must carry the id that the first one was given.
    assert [body["session_id"] for body in seen] == [None, SESSION]
