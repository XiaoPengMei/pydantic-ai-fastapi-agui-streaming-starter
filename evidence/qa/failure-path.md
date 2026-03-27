# Failure Path

Tool: Bash

```bash
python - <<'PY'
import asyncio
import httpx
from pydantic_ai_fastapi_agui_streaming_starter.app import app

async def main() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url='http://localtest') as client:
        response = await client.post('/chat', json={'messages': []})
        print(int(response.status_code))

asyncio.run(main())
PY
```

Expected result: `422`, showing the route relies on real AG-UI request validation instead of fake local event logging.
