# MCP + FastMCP + LangChain Tutorial

A hands-on, beginner-friendly tutorial project showing how to build **Model Context Protocol (MCP)** servers with **FastMCP** in Python and connect them to **LangChain** agents (as well as pure MCP clients).

---

## Architecture Overview

```text
┌─────────────────────────────────────────────────────────────────┐
│                        Clients (clients/)                       │
│  • langchain_agent_client.py   (LangChain + Groq + MCP Tools)   │
│  • resources_and_prompts_demo.py (Adapters: Tools/Res/Prompts)  │
│  • direct_mcp_client.py        (Pure MCP SDK, no LLM needed)    │
└───────────────┬───────────────────────────────┬─────────────────┘
                │ stdio (subprocess)            │ streamable-http
                ▼                               ▼
┌───────────────────────────────┐ ┌───────────────────────────────┐
│     Local stdio Servers       │ │      HTTP MCP Server          │
│  • math_server.py             │ │  • weather_server.py          │
│  • notes_server.py            │ │    (http://127.0.0.1:8000/mcp)│
│  • prompts_server.py          │ └───────────────────────────────┘
│  • advanced_fastmcp_server.py │
└───────────────────────────────┘
```

---

## Folder Structure

```text
mcp-langchain-tutorial/
├── README.md                              # You are here
├── pyproject.toml                         # Project dependencies & metadata
├── requirements.txt                       # Pip-compatible dependency list
├── main.py                                # Quick-start command summary
│
├── docs/                                  # Step-by-step conceptual guides
│   ├── 01-mcp-concepts.md                 # Tools vs Resources vs Prompts & Transports
│   ├── 02-fastmcp-deep-dive.md            # Context, lifespan, progress, structured output
│   └── 03-langchain-integration.md        # MultiServerMCPClient & LangChain agents
│
├── servers/                               # Progressive FastMCP server examples
│   ├── math_server.py                     # 1. Basic stdio Tools (arithmetic)
│   ├── weather_server.py                  # 2. Async streamable-http Tool (Open-Meteo API)
│   ├── notes_server.py                    # 3. Resources + URI Templates + Tools
│   ├── prompts_server.py                  # 4. Reusable MCP Prompts
│   └── advanced_fastmcp_server.py         # 5. Context, Progress, Lifespan, Pydantic, Annotations
│
└── clients/                               # Clients that consume the servers
    ├── direct_mcp_client.py               # Pure MCP SDK client (runs all demos, no API key)
    ├── resources_and_prompts_demo.py      # LangChain adapter demo (no API key)
    └── langchain_agent_client.py          # Full LangChain + Groq agent client
```

---

## Quick Start

### 1. Activate the environment
Using `uv` (recommended):
```bash
uv sync
source .venv/bin/activate
```
Or with `pip`:
```bash
pip install -r requirements.txt
```

### 2. Run the Pure MCP Demos (No API Key Required)
Test Tools, Resources, Resource Templates, Prompts, Context logging, Progress reporting, Lifespan state, and Structured Output in one command:
```bash
python clients/direct_mcp_client.py
```

### 3. Test LangChain Adapter Loading (No API Key Required)
See how `MultiServerMCPClient` converts MCP Tools, Resources, and Prompts into LangChain objects:
```bash
python clients/resources_and_prompts_demo.py
```

### 4. Run the Full LangChain + Groq Agent
1. Add your Groq API key to `.env`:
   ```env
   GROQ_API_KEY=your_key_here
   ```
2. Start the HTTP weather server in **Terminal 1**:
   ```bash
   python servers/weather_server.py
   ```
3. Run the LangChain agent in **Terminal 2**:
   ```bash
   python clients/langchain_agent_client.py
   ```

---

## Learning Path

1. Read [01 — MCP Concepts](docs/01-mcp-concepts.md) and inspect [servers/math_server.py](servers/math_server.py) and [servers/weather_server.py](servers/weather_server.py).
2. Learn **Resources** and **Prompts** in [servers/notes_server.py](servers/notes_server.py) and [servers/prompts_server.py](servers/prompts_server.py).
3. Explore **FastMCP's advanced features** (`Context`, `lifespan`, Pydantic structured output, `ToolAnnotations`, `custom_route`) in [02 — FastMCP Deep Dive](docs/02-fastmcp-deep-dive.md) and [servers/advanced_fastmcp_server.py](servers/advanced_fastmcp_server.py).
4. Connect everything to **LangChain** with [03 — LangChain Integration](docs/03-langchain-integration.md) and [clients/langchain_agent_client.py](clients/langchain_agent_client.py).
