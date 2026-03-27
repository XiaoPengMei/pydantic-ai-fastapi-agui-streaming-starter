from __future__ import annotations

import asyncio
from importlib import import_module
from importlib.util import find_spec

import httpx

from pydantic_ai_fastapi_agui_streaming_starter.contract import build_demo_payload


def test_demo_payload_matches_minimal_ag_ui_shape() -> None:
    payload = build_demo_payload()
    assert payload["threadId"] == "thread-local-proof"
    assert payload["runId"] == "run-local-proof"
    assert payload["tools"] == []
    assert payload["context"] == []
    assert len(payload["messages"]) == 1


AG_UI_AVAILABLE = find_spec("ag_ui") is not None

if AG_UI_AVAILABLE:
    app = import_module("pydantic_ai_fastapi_agui_streaming_starter.app").app
    collect_events = import_module(
        "pydantic_ai_fastapi_agui_streaming_starter.demo_consumer"
    ).collect_events


def test_chat_stream_emits_custom_event_and_text() -> None:
    if not AG_UI_AVAILABLE:
        return

    events = asyncio.run(collect_events(demo_user="pytest-user", request_id="req-pytest"))

    event_types = [event["type"] for event in events]
    assert "RUN_STARTED" in event_types
    assert "CUSTOM" in event_types
    assert "TEXT_MESSAGE_CONTENT" in event_types
    assert event_types[-1] == "RUN_FINISHED"

    custom_event = next(event for event in events if event["type"] == "CUSTOM")
    assert custom_event["name"] == "request-context"
    assert custom_event["value"] == {
        "demo_user": "pytest-user",
        "request_id": "req-pytest",
        "path": "/chat",
    }

    streamed_text = "".join(
        event["delta"] for event in events if event["type"] == "TEXT_MESSAGE_CONTENT"
    )
    assert "pytest-user" in streamed_text
    assert "req-pytest" in streamed_text


def test_chat_rejects_invalid_ag_ui_payload() -> None:
    if not AG_UI_AVAILABLE:
        return

    async def make_request() -> int:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://localtest") as client:
            response = await client.post("/chat", json={"messages": []})
        return response.status_code

    assert asyncio.run(make_request()) == 422
