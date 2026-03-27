from __future__ import annotations

import argparse
import asyncio
import json
from typing import cast

import httpx

from pydantic_ai_fastapi_agui_streaming_starter.app import app
from pydantic_ai_fastapi_agui_streaming_starter.contract import (
    build_demo_payload,
    parse_sse_lines,
)


JsonDict = dict[str, object]


async def collect_events(
    *,
    url: str | None = None,
    demo_user: str = "local-script-user",
    request_id: str = "req-local-script",
) -> list[JsonDict]:
    headers = {
        "accept": "text/event-stream",
        "x-demo-user": demo_user,
        "x-request-id": request_id,
    }
    payload = build_demo_payload()

    if url is None:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://localtest") as client:
            async with client.stream("POST", "/chat", json=payload, headers=headers) as response:
                response.raise_for_status()
                lines = [line async for line in response.aiter_lines() if line]
    else:
        async with httpx.AsyncClient() as client:
            async with client.stream("POST", url, json=payload, headers=headers) as response:
                response.raise_for_status()
                lines = [line async for line in response.aiter_lines() if line]

    return [cast(JsonDict, event) for event in parse_sse_lines(lines)]


def format_event(event: JsonDict) -> str:
    event_type = cast(str, event.get("type", "UNKNOWN"))
    if event_type == "CUSTOM":
        return (
            f"{event_type} {cast(str, event['name'])}: "
            f"{json.dumps(event['value'], sort_keys=True)}"
        )
    if event_type == "TEXT_MESSAGE_CONTENT":
        return f"{event_type}: {cast(str, event['delta'])}"
    return f"{event_type}: {json.dumps(event, sort_keys=True)}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Consume one local AG-UI stream from POST /chat.")
    _ = parser.add_argument("--url", help="Optional full /chat URL, e.g. http://127.0.0.1:8000/chat")
    _ = parser.add_argument("--demo-user", default="local-script-user")
    _ = parser.add_argument("--request-id", default="req-local-script")
    args = parser.parse_args()

    events = asyncio.run(
        collect_events(url=args.url, demo_user=args.demo_user, request_id=args.request_id)
    )
    for event in events:
        print(format_event(event))


if __name__ == "__main__":
    main()
