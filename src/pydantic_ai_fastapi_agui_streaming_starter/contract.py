from __future__ import annotations

from dataclasses import dataclass
import json


@dataclass(frozen=True)
class ChatRequestContext:
    demo_user: str
    request_id: str
    path: str


JsonDict = dict[str, object]


def build_demo_payload() -> JsonDict:
    return {
        "threadId": "thread-local-proof",
        "runId": "run-local-proof",
        "state": {},
        "messages": [
            {
                "id": "msg-local-proof",
                "role": "user",
                "content": "Show one streamed tool event and one text response.",
            }
        ],
        "tools": [],
        "context": [],
        "forwardedProps": {},
    }


def parse_sse_lines(lines: list[str]) -> list[JsonDict]:
    events: list[JsonDict] = []
    for line in lines:
        if line.startswith("data: "):
            events.append(json.loads(line[6:]))
    return events
