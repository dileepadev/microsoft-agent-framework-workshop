"""
OpsAgent in Streamlit — one of two clients for the same API.

    uv run streamlit run streamlit_app.py
"""

from __future__ import annotations

from collections.abc import Iterator

import streamlit as st

from api_client import ApiError, base_url, connect, health, stream_chat

st.set_page_config(page_title="OpsAgent", page_icon="🤖")

EXAMPLES = [
    "What should I check before deploying a Container App?",
    "Our API is returning 429 from Cosmos DB. What now?",
    "Is App Service healthy in West Europe?",
]


@st.cache_resource
def http():
    """One connection pool, shared by every rerun of this script."""
    return connect()


def reset() -> None:
    st.session_state.messages = []
    st.session_state.session_id = None


if "messages" not in st.session_state:
    reset()

with st.sidebar:
    st.header("OpsAgent")
    try:
        info = health(http())
        st.success(f"{info['provider']} · {info['model']}")
        if not info["docs_search"]:
            st.warning("Microsoft Learn search is off.")
    except ApiError as error:
        st.error(str(error))
        st.caption("Start it with `uv run fastapi dev api.py` from `app/`.")
    st.caption(f"API: {base_url()}")
    st.button("New conversation", on_click=reset, width="stretch")

st.title("OpsAgent")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message.get("tools"):
            st.caption("Used " + ", ".join(message["tools"]))
        st.markdown(message["text"])

prompt = st.chat_input("Ask about a service, an error or a deployment", max_chars=8000)
if not st.session_state.messages and not prompt:
    choice = st.pills("Try one of these", EXAMPLES, key="example")
    prompt = choice

if prompt:
    st.session_state.messages.append({"role": "user", "text": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        used = st.empty()
        tools: list[str] = []
        parts: list[str] = []

        def answer() -> Iterator[str]:
            for event, data in stream_chat(http(), prompt, st.session_state.session_id):
                if event == "session":
                    st.session_state.session_id = data["session_id"]
                elif event == "tool":
                    tools.append(data["name"])
                    used.caption("Used " + ", ".join(tools))
                elif event == "delta":
                    parts.append(data["text"])
                    yield data["text"]

        try:
            st.write_stream(answer())
        except ApiError as error:
            st.error(str(error))
    if parts:
        st.session_state.messages.append(
            {"role": "assistant", "text": "".join(parts), "tools": tools}
        )
