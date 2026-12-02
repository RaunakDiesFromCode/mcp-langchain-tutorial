"""Shows how `langchain-mcp-adapters` loads Tools, Resources, and Prompts.

No LLM API key is required to run this script — it demonstrates the adapter
layer that converts MCP primitives into LangChain objects:
- MCP Tools     -> LangChain `BaseTool` objects (`client.get_tools()`)
- MCP Resources -> LangChain `Blob` objects (`client.get_resources()`)
- MCP Prompts   -> LangChain `HumanMessage` / `AIMessage` lists (`client.get_prompt()`)

Usage:
    python clients/resources_and_prompts_demo.py
"""

import asyncio
import sys
from pathlib import Path

from langchain_mcp_adapters.client import MultiServerMCPClient

SERVERS_DIR = Path(__file__).resolve().parent.parent / "servers"


async def main() -> None:
    client = MultiServerMCPClient(
        {
            "math": {
                "command": sys.executable,
                "args": [str(SERVERS_DIR / "math_server.py")],
                "transport": "stdio",
            },
            "notes": {
                "command": sys.executable,
                "args": [str(SERVERS_DIR / "notes_server.py")],
                "transport": "stdio",
            },
            "prompts": {
                "command": sys.executable,
                "args": [str(SERVERS_DIR / "prompts_server.py")],
                "transport": "stdio",
            },
        }
    )

    # 1. Load Tools from all configured servers
    tools = await client.get_tools()
    print("=== LangChain Tools ===")
    for tool in tools:
        print(f"- {tool.name}: {tool.description}")

    # 2. Load Resources from the 'notes' server
    blobs = await client.get_resources("notes", uris=["notes://list"])
    print("\n=== LangChain Resource Blobs (notes://list) ===")
    for blob in blobs:
        print(f"URI={blob.metadata.get('uri')} | data=\n{blob.as_string()}")

    # 3. Load a Prompt from the 'prompts' server as LangChain messages
    messages = await client.get_prompt(
        "prompts",
        "code_review",
        arguments={"code": "def add(a, b): return a + b", "language": "python"},
    )
    print("\n=== LangChain Prompt Messages (code_review) ===")
    for msg in messages:
        print(f"- {type(msg).__name__}: {msg.content}")


if __name__ == "__main__":
    asyncio.run(main())
