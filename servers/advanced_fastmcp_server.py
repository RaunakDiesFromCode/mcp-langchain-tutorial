"""Advanced FastMCP showcase: Context, Lifespan, Structured Output, Annotations & Custom Routes.

This server demonstrates the extra capabilities FastMCP gives you beyond basic tools:
1. `instructions` — Server-level guidance sent to clients on connect.
2. `lifespan` — Startup/shutdown lifecycle hook for shared state (DB pools, caches, etc.).
3. `Context` (`ctx: Context`) — Access logging (`ctx.info`), progress reporting
   (`ctx.report_progress`), and lifespan state inside tools.
4. Structured output — Returning a Pydantic `BaseModel` produces validated JSON output
   with an automatic output schema.
5. `ToolAnnotations` — Hints (`readOnlyHint`, `idempotentHint`, `destructiveHint`)
   telling clients whether a tool is safe to auto-approve.
6. `@mcp.custom_route` — Expose standard HTTP endpoints (like `/health`) alongside `/mcp`
   when running with `streamable-http`.
"""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import datetime, timezone

from mcp.server.fastmcp import Context, FastMCP
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field
from starlette.requests import Request
from starlette.responses import JSONResponse


# ---------------------------------------------------------------------------
# 1. Lifespan: initialize shared state on startup, clean up on shutdown
# ---------------------------------------------------------------------------


@dataclass
class AppState:
    """Shared state available to every tool via Context."""

    started_at: str
    request_count: int = 0
    history: list[str] = field(default_factory=list)


@asynccontextmanager
async def app_lifespan(server: FastMCP) -> AsyncIterator[AppState]:
    """Run once when the server starts and clean up when it stops."""
    state = AppState(started_at=datetime.now(timezone.utc).isoformat())
    try:
        yield state
    finally:
        state.history.clear()


mcp = FastMCP(
    "AdvancedDemo",
    instructions="Demonstrates FastMCP Context, lifespan state, progress, and structured output.",
    lifespan=app_lifespan,
)


# ---------------------------------------------------------------------------
# 2. Structured output model (Pydantic)
# ---------------------------------------------------------------------------


class TextStats(BaseModel):
    """Structured analysis returned by `analyze_text`."""

    word_count: int = Field(description="Total number of whitespace-separated words.")
    char_count: int = Field(description="Total character length including spaces.")
    line_count: int = Field(description="Number of lines in the text.")
    unique_words: int = Field(description="Count of distinct case-insensitive words.")


# ---------------------------------------------------------------------------
# 3. Tools using ToolAnnotations, Context, and Lifespan state
# ---------------------------------------------------------------------------


@mcp.tool(
    annotations=ToolAnnotations(
        title="Analyze Text",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
async def analyze_text(text: str, ctx: Context) -> TextStats:
    """Compute word, character, line, and unique-word statistics for a block of text."""
    state: AppState = ctx.request_context.lifespan_context
    state.request_count += 1
    state.history.append(f"analyze_text (len={len(text)})")

    await ctx.info(f"Analyzing {len(text)} characters (request #{state.request_count})")

    words = text.split()
    return TextStats(
        word_count=len(words),
        char_count=len(text),
        line_count=len(text.splitlines()) if text else 0,
        unique_words=len({w.lower().strip(".,!?;:\"'") for w in words}),
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Run Batch Job",
        readOnlyHint=True,
        idempotentHint=True,
    )
)
async def run_batch_job(steps: int, ctx: Context) -> str:
    """Simulate a multi-step job that streams logs and progress updates to the client."""
    if steps < 1 or steps > 10:
        raise ValueError("steps must be between 1 and 10.")

    for step in range(1, steps + 1):
        await ctx.info(f"Processing step {step}/{steps}...")
        await ctx.report_progress(progress=step, total=steps)
        await asyncio.sleep(0.05)

    return f"Completed {steps} steps successfully."


@mcp.tool(
    annotations=ToolAnnotations(
        title="Server Stats",
        readOnlyHint=True,
        idempotentHint=True,
    )
)
def get_server_stats(ctx: Context) -> dict[str, object]:
    """Inspect shared lifespan state (uptime timestamp and tool call history)."""
    state: AppState = ctx.request_context.lifespan_context
    return {
        "started_at": state.started_at,
        "request_count": state.request_count,
        "recent_calls": state.history[-5:],
    }


# ---------------------------------------------------------------------------
# 4. Custom HTTP route (active when running with streamable-http / sse)
# ---------------------------------------------------------------------------


@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Request) -> JSONResponse:
    """Standard HTTP health endpoint for load balancers or uptime checks."""
    return JSONResponse({"status": "ok", "server": "AdvancedDemo"})


if __name__ == "__main__":
    # Run over stdio by default so any local client can spawn it directly.
    # Switch to transport="streamable-http" to expose /mcp and /health over HTTP.
    mcp.run(transport="stdio")
