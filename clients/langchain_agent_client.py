"""LangChain + LangGraph agent connected to multiple MCP servers.

Prerequisites:
1. Set GROQ_API_KEY in `.env`.
2. Start the weather HTTP server in another terminal:
       python servers/weather_server.py
3. Run this client:
       python clients/langchain_agent_client.py
"""

import asyncio
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent.parent
SERVERS_DIR = ROOT_DIR / "servers"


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
            "weather": {
                "url": "http://127.0.0.1:8000/mcp",
                "transport": "streamable_http",
            },
        }
    )

    # Load all MCP tools from the configured servers as LangChain-compatible tools.
    tools = await client.get_tools()
    print(f"Loaded {len(tools)} tools: {[t.name for t in tools]}")

    model = ChatGroq(model="qwen/qwen3.8-27b")
    agent = create_agent(model, tools)

    math_response = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "What's (3 + 5) * 12?"}]}
    )
    print("\nMath Response:", math_response["messages"][-1].content)

    weather_response = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "What's the weather of Kolkata?"}]}
    )
    print("\nWeather Response:", weather_response["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
