# Release Evidence

## Status
`pydantic-ai-fastapi-agui-streaming-starter` is now a release-ready local proof repo.

## What was verified

- `pytest`
- `python -m build`
- `python -m pydantic_ai_fastapi_agui_streaming_starter.demo_consumer`
- invalid AG-UI payload returns `422`

## Proof point

The demo stream includes both:

- streamed assistant text
- a real AG-UI `CUSTOM` event named `request-context` carrying request metadata such as `demo_user`, `request_id`, and `/chat`

## Scope check

- One FastAPI `POST /chat` route only
- One request-scoped dependency object only
- One tool-emitted `CUSTOM request-context` event only
- One local stream consumer only; no full frontend app or background worker stack

The scaffold marker file `.github-demand-loop-scaffold.json` must stay removed once these release checks pass.
