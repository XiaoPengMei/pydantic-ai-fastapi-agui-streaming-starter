# PydanticAI FastAPI AG-UI streaming starter

`pydantic-ai-fastapi-agui-streaming-starter` 是一个很小的本地 proof repo，用来证明一件具体的事情：**FastAPI `POST /chat` 路由可以通过 PydanticAI 真正流出 AG-UI 风格事件，而不是只停留在文档级示例**。

## 这个仓库证明什么

- 一个 FastAPI `POST /chat` 路由，使用 `AGUIAdapter.dispatch_request(...)`
- 一个从请求头构造出来的 request-scoped dependency object
- 一个 PydanticAI tool，通过 `ToolReturn(metadata=[...])` 发出真实 `CustomEvent`
- 一个最小本地 stream consumer，打开 `/chat` 并打印 AG-UI 事件流
- 一套快速本地验证：测试、构建、consumer proof

这个仓库刻意保持很小：**没有** auth、数据库、后台 worker，也没有多轮聊天 UI。

## 最小实现结构

- `src/pydantic_ai_fastapi_agui_streaming_starter/app.py`：定义 FastAPI app、request context、agent、tool 和 `/chat` 路由
- `src/pydantic_ai_fastapi_agui_streaming_starter/demo_consumer.py`：打开一个本地流并打印 AG-UI 事件
- `tests/test_smoke.py`：覆盖 happy path 和一个 `422` failure path

## 本地运行

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
python -m pydantic_ai_fastapi_agui_streaming_starter.demo_consumer
```

示例输出会包含这些关键信号：

```text
RUN_STARTED
TOOL_CALL_RESULT
CUSTOM request-context
TEXT_MESSAGE_CONTENT
RUN_FINISHED
```

其中 assistant 文本故意保持简单、分块输出：`TestModel` 会把 tool 返回值转成最终流式文本，这样 proof 可以保持本地、确定、可复现。

## 也可以起本地服务

```bash
. .venv/bin/activate
uvicorn pydantic_ai_fastapi_agui_streaming_starter.app:app --reload
python -m pydantic_ai_fastapi_agui_streaming_starter.demo_consumer --url http://127.0.0.1:8000/chat
```

## 验证命令

```bash
. .venv/bin/activate
pytest
python -m build
python -m pydantic_ai_fastapi_agui_streaming_starter.demo_consumer
```

## 范围边界

这个 proof 只证明：

- `/chat` 可以真实流出 AG-UI 事件
- 一个 tool 可以把 request context 作为 `CUSTOM request-context` 事件发给客户端
- 一个最小 consumer 能收到 text + custom event

它**不**证明：

- 完整生产级聊天产品
- 多轮复杂 agent orchestration
- durable state / replay / background queue
