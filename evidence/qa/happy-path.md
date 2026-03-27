# Happy Path

Tool: Bash

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
pytest
python -m build
python -m pydantic_ai_fastapi_agui_streaming_starter.demo_consumer
```

Expected result: tests pass, the package build succeeds, and the consumer prints `CUSTOM request-context` plus streamed `TEXT_MESSAGE_CONTENT` events.
