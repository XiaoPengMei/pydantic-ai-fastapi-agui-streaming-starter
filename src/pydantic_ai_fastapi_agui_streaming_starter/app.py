from __future__ import annotations

from uuid import uuid4

from ag_ui.core.events import CustomEvent
from fastapi import FastAPI, Request
from pydantic_ai import Agent, RunContext
from pydantic_ai.ag_ui import AGUIAdapter
from pydantic_ai.models.test import TestModel
from pydantic_ai.messages import ToolReturn

from pydantic_ai_fastapi_agui_streaming_starter.contract import ChatRequestContext


chat_agent = Agent(
    TestModel(),
    deps_type=ChatRequestContext,
    name="local_agui_streaming_proof",
    system_prompt=(
        "This starter proves one streamed tool call and one streamed assistant text response."
    ),
)


@chat_agent.tool
async def emit_request_context(ctx: RunContext[ChatRequestContext]) -> ToolReturn:
    """Emit one custom event that exposes request-scoped metadata to the client."""

    summary = (
        f"local proof for {ctx.deps.demo_user} on {ctx.deps.path} "
        f"with request id {ctx.deps.request_id}"
    )
    return ToolReturn(
        summary,
        metadata=[
            CustomEvent(
                name="request-context",
                value={
                    "demo_user": ctx.deps.demo_user,
                    "request_id": ctx.deps.request_id,
                    "path": ctx.deps.path,
                },
            )
        ],
    )


app = FastAPI(title="PydanticAI FastAPI AG-UI streaming starter", version="0.1.0")


def build_request_context(request: Request) -> ChatRequestContext:
    return ChatRequestContext(
        demo_user=request.headers.get("x-demo-user", "local-user"),
        request_id=request.headers.get("x-request-id", f"req-{uuid4().hex[:8]}"),
        path=request.url.path,
    )


@app.post("/chat")
async def chat(request: Request):
    return await AGUIAdapter.dispatch_request(
        request,
        agent=chat_agent,
        deps=build_request_context(request),
    )
