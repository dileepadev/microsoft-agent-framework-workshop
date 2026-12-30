"""
Talks to the OpsAgent API. No Streamlit in here, so it can be tested alone.

The only setting is where the API is:

    API_BASE_URL    default http://localhost:8000
"""

from __future__ import annotations

import json
import os
from collections.abc import Iterable, Iterator
from typing import Any

import httpx

DEFAULT_URL = "http://localhost:8000"

# A small model on a laptop can think for minutes before its first word, and a
# sleeping free host takes about one to wake. Failing to connect is quick to spot.
TIMEOUT = httpx.Timeout(300, connect=10)


class ApiError(RuntimeError):
    """The API could not be reached or refused. The message is safe to show."""


def base_url() -> str:
    return (os.getenv("API_BASE_URL") or DEFAULT_URL).rstrip("/")


def parse_events(lines: Iterable[str]) -> Iterator[tuple[str, dict[str, Any]]]:
    """Turn server-sent event lines into (event, data) pairs."""
    event = "message"
    for line in lines:
        if line.startswith("event:"):
            event = line[6:].strip()
        elif line.startswith("data:"):
            yield event, json.loads(line[5:])
            event = "message"


def health(http: httpx.Client) -> dict[str, Any]:
    try:
        return http.get("/health", timeout=10).raise_for_status().json()
    except (httpx.HTTPError, ValueError) as error:
        raise ApiError(f"No OpsAgent API at {http.base_url}") from error


def stream_chat(
    http: httpx.Client, message: str, session_id: str | None
) -> Iterator[tuple[str, dict[str, Any]]]:
    """
    Send one turn and yield its events as they arrive.

    Raises:
        ApiError: The API is unreachable, refused the request, reported a
            failure, or stopped before it finished answering.
    """
    body = {"message": message, "session_id": session_id}
    finished = False
    try:
        with http.stream("POST", "/chat/stream", json=body) as response:
            if response.status_code == 422:
                raise ApiError("The API refused that message. It may be too long.")
            response.raise_for_status()
            for event, data in parse_events(response.iter_lines()):
                if event == "error":
                    raise ApiError(data["message"])
                finished = event == "done"
                yield event, data
    except httpx.HTTPError as error:
        raise ApiError(f"Lost the connection to {http.base_url}") from error
    if not finished:
        raise ApiError("The answer stopped before it was complete.")


def connect() -> httpx.Client:
    return httpx.Client(base_url=base_url(), timeout=TIMEOUT)
