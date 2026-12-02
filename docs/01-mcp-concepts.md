# 01 — MCP Concepts (Model Context Protocol)

## What is MCP?

The **Model Context Protocol (MCP)** is an open standard that lets AI applications (clients/agents) connect to external data and actions (servers) through one consistent protocol—similar to how USB-C gives every device a standard port.

Instead of writing custom glue code for every API or database inside your agent, you expose them once as an **MCP server**, and any MCP-compatible client (LangChain, Claude Desktop, Cursor, custom Python scripts) can use them.

---

## The Three Core Primitives

An MCP server can expose three kinds of capabilities:

| Primitive | Decorator in FastMCP | Who controls it? | What is it for? | Example in this repo |
| :--- | :--- | :--- | :--- | :--- |
| **Tools** | `@mcp.tool()` | **Model-controlled** (the LLM decides when to call it) | Actions, computations, API calls, mutations | `add`, `get_weather`, `create_note` |
| **Resources** | `@mcp.resource("uri")` | **Application-controlled** (the client fetches it as context) | Read-only data addressed by URI | `notes://list`, `notes://{note_id}` |
| **Prompts** | `@mcp.prompt()` | **User/App-controlled** (loaded on demand like slash commands) | Reusable, parameterized prompt templates | `explain_concept`, `code_review` |

### When to use a Tool vs. a Resource?
- Use a **Tool** when the LLM needs to *do something* or *look something up dynamically* with parameters (e.g., `multiply(a, b)`, `get_weather(location)`, `create_note(...)`).
- Use a **Resource** when you want to *expose read-only data* at a stable URI (e.g., `notes://list`, `config://settings`, `file://readme.md`) that the client application can read and attach to context.

---

## Transports: How Client and Server Talk

MCP supports multiple ways to send JSON-RPC 2.0 messages between client and server:

### 1. `stdio` (Standard Input / Output)
- **How it works:** The client launches the server as a local subprocess (`python servers/math_server.py`) and sends newline-delimited JSON-RPC messages over `stdin` and `stdout`.
- **Best for:** Local tools, CLI utilities, fast prototyping, zero network/port setup.
- **Examples in this repo:** `servers/math_server.py`, `servers/notes_server.py`, `servers/prompts_server.py`, `servers/advanced_fastmcp_server.py`.

### 2. `streamable-http`
- **How it works:** The server runs as a persistent HTTP service (by default on `http://127.0.0.1:8000/mcp`). Clients connect to that URL over HTTP.
- **Best for:** Remote servers, shared microservices, containerized deployments, or long-lived services that multiple clients connect to.
- **Example in this repo:** `servers/weather_server.py`.

> **Note:** In `FastMCP`, the transport name is `"streamable-http"` (hyphen), while in `langchain-mcp-adapters` (`MultiServerMCPClient`), the config key is `"streamable_http"` (underscore).
