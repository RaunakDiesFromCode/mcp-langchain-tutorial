"""Project overview and quick-start helper for mcp-langchain-tutorial."""


def main() -> None:
    print("MCP + FastMCP + LangChain Tutorial")
    print("=" * 40)
    print("1. Run all MCP/FastMCP demos (no API key needed):")
    print("     python clients/direct_mcp_client.py")
    print("2. Inspect LangChain adapter conversion (Tools, Resources, Prompts):")
    print("     python clients/resources_and_prompts_demo.py")
    print("3. Run the full LangChain + Groq agent:")
    print("     Terminal 1: python servers/weather_server.py")
    print("     Terminal 2: python clients/langchain_agent_client.py")
    print("\nSee README.md and docs/ for step-by-step guides.")


if __name__ == "__main__":
    main()
