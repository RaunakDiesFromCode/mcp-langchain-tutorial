"""Pure MCP Python SDK client — no LLM or API key required.

Run this script to inspect and test every MCP primitive directly:
- Tools (`math_server.py`)
- Resources & Resource Templates (`notes_server.py`)
- Prompts (`prompts_server.py`)
- FastMCP Context logs, progress reporting, lifespan state & structured output
  (`advanced_fastmcp_server.py`)

Usage:
    python clients/direct_mcp_client.py
"""

import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import LoggingMessageNotificationParams

SERVERS_DIR = Path(__file__).resolve().parent.parent / "servers"


def _server_params(filename: str) -> StdioServerParameters:
    return StdioServerParameters(
        command=sys.executable,
        args=[str(SERVERS_DIR / filename)],
    )


async def demo_math_server() -> None:
    print("\n=== 1. Math Server (Tools) ===")
    async with stdio_client(_server_params("math_server.py")) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("Available tools:", [t.name for t in tools.tools])

            result = await session.call_tool("multiply", {"a": 8, "b": 12})
            print("multiply(8, 12) ->", result.content[0].text)


async def demo_notes_server() -> None:
    print("\n=== 2. Notes Server (Resources + Templates + Tools) ===")
    async with stdio_client(_server_params("notes_server.py")) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            resources = await session.list_resources()
            print("Static resources:", [str(r.uri) for r in resources.resources])

            templates = await session.list_resource_templates()
            print("Resource templates:", [t.uriTemplate for t in templates.resourceTemplates])

            # Read a static resource
            index = await session.read_resource("notes://list")
            print("notes://list ->\n" + index.contents[0].text)

            # Read a templated resource
            note = await session.read_resource("notes://mcp-basics")
            print("notes://mcp-basics ->\n" + note.contents[0].text)

            # Call a tool to add a new note, then read it via resource template
            created = await session.call_tool(
                "create_note",
                {
                    "note_id": "fastmcp",
                    "title": "FastMCP",
                    "content": "FastMCP turns Python type hints and decorators into MCP servers.",
                },
            )
            print("Tool result:", created.content[0].text)

            new_note = await session.read_resource("notes://fastmcp")
            print("notes://fastmcp ->\n" + new_note.contents[0].text)


async def demo_prompts_server() -> None:
    print("\n=== 3. Prompts Server (Reusable Prompt Templates) ===")
    async with stdio_client(_server_params("prompts_server.py")) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            prompts = await session.list_prompts()
            print("Available prompts:", [p.name for p in prompts.prompts])

            rendered = await session.get_prompt(
                "explain_concept",
                arguments={"topic": "MCP Resources", "audience": "Python"},
            )
            print("Rendered 'explain_concept' prompt:")
            for msg in rendered.messages:
                print(f"  [{msg.role}] {msg.content.text}")


async def demo_advanced_server() -> None:
    print("\n=== 4. Advanced FastMCP Server (Context, Progress, Lifespan, Structured Output) ===")

    async def on_logging(params: LoggingMessageNotificationParams) -> None:
        print(f"  [server log:{params.level}] {params.data}")

    async def on_progress(progress: float, total: float | None, message: str | None) -> None:
        print(f"  [progress] {progress}/{total}")

    async with stdio_client(_server_params("advanced_fastmcp_server.py")) as (read, write):
        async with ClientSession(read, write, logging_callback=on_logging) as session:
            init_result = await session.initialize()
            print("Server instructions:", init_result.instructions)

            # 1) Structured output tool
            analysis = await session.call_tool(
                "analyze_text",
                {"text": "FastMCP makes building MCP servers in Python fast and clean."},
            )
            print("analyze_text structuredContent:", analysis.structuredContent)

            # 2) Progress reporting + Context logging
            job = await session.call_tool(
                "run_batch_job",
                {"steps": 3},
                progress_callback=on_progress,
            )
            print("run_batch_job ->", job.content[0].text)

            # 3) Lifespan shared state
            stats = await session.call_tool("get_server_stats", {})
            print("get_server_stats ->", stats.content[0].text)


async def main() -> None:
    await demo_math_server()
    await demo_notes_server()
    await demo_prompts_server()
    await demo_advanced_server()


if __name__ == "__main__":
    asyncio.run(main())
