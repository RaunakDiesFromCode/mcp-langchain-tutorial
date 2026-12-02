# 02 — FastMCP Deep Dive: What Else Can You Do?

`FastMCP` (from `mcp.server.fastmcp`) is the high-level Python framework included in the official `mcp` SDK. Beyond basic `@mcp.tool()` functions, it gives you a lot of production-ready features with minimal boilerplate.

See `servers/advanced_fastmcp_server.py` for a working example of all of these!

---

## 1. Server `instructions`
Pass `instructions="..."` when creating `FastMCP(...)` to give clients high-level guidance on how and when to use your server:

```python
mcp = FastMCP(
    "Notes",
    instructions="Manage short study notes. Read notes via resources or modify them via tools.",
)
```

---

## 2. `Context` Injection (`ctx: Context`)
Add `ctx: Context` to any tool (or resource) signature and FastMCP automatically injects the current request context. You can use `ctx` to:

- **Send logs to the client:** `await ctx.info("...")`, `await ctx.warning("...")`, `await ctx.error("...")`, `await ctx.debug("...")`
- **Report progress on long tasks:** `await ctx.report_progress(progress=step, total=steps)`
- **Read another resource from inside a tool:** `await ctx.read_resource("notes://list")`
- **Access shared lifespan state:** `ctx.request_context.lifespan_context`

---

## 3. `lifespan` (Startup & Shutdown State)
If your server needs a database connection, HTTP client pool, or in-memory cache initialized once at startup and cleaned up on shutdown, pass an `@asynccontextmanager` to `lifespan=...`:

```python
@asynccontextmanager
async def app_lifespan(server: FastMCP) -> AsyncIterator[AppState]:
    state = AppState(started_at=...)
    try:
        yield state
    finally:
        state.history.clear()

mcp = FastMCP("AdvancedDemo", lifespan=app_lifespan)
```

Inside any tool, read it via `ctx.request_context.lifespan_context`.

---

## 4. Structured Output with Pydantic
Return a Pydantic `BaseModel` from a tool instead of a plain string:

```python
class TextStats(BaseModel):
    word_count: int
    char_count: int
    line_count: int
    unique_words: int

@mcp.tool()
async def analyze_text(text: str, ctx: Context) -> TextStats:
    ...
```

FastMCP automatically generates the output JSON schema and populates `structuredContent` in the tool response, making downstream parsing reliable.

---

## 5. `ToolAnnotations` (Safety & Behavior Hints)
Use `ToolAnnotations` to tell clients whether a tool is read-only, idempotent, or destructive:

```python
from mcp.types import ToolAnnotations

@mcp.tool(
    annotations=ToolAnnotations(
        title="Analyze Text",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
```

Clients (like IDE assistants) can use these hints to decide whether a tool is safe to auto-run or needs user confirmation.

---

## 6. Resource Templates (`@mcp.resource("scheme://{param}")`)
Expose parameterized read-only data using URI templates, as shown in `servers/notes_server.py`:

```python
@mcp.resource("notes://{note_id}", mime_type="text/plain")
def get_note_resource(note_id: str) -> str:
    ...
```

---

## 7. Custom HTTP Routes (`@mcp.custom_route`)
When running with `streamable-http`, you can mount extra HTTP endpoints (like `/health` or `/metrics`) right alongside `/mcp`:

```python
@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok"})
```

---

## 8. Other Built-in FastMCP Capabilities
- **Autocomplete (`@mcp.completion()`):** Provide argument auto-completion suggestions for prompt or resource template parameters.
- **Media helpers (`Image`, `Audio`):** Return images or audio bytes from tools with `from mcp.server.fastmcp import Image, Audio`.
- **User elicitation (`ctx.elicit(...)`):** Ask the user for structured input mid-tool-execution when the client supports elicitation.
- **Server composition / ASGI mounting:** Access `mcp.streamable_http_app()` or `mcp.sse_app()` to mount an MCP server inside a larger FastAPI or Starlette app.
