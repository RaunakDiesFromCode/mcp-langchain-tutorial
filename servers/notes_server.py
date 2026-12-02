"""MCP server demonstrating Resources, Resource Templates, and Tools together.

Key MCP concept:
- **Resources** (`@mcp.resource("...")`): Read-only data addressed by a URI
  (like `notes://list` or `notes://welcome`). Clients/apps fetch them to inject
  context into an LLM.
- **Resource Templates** (`@mcp.resource("notes://{note_id}")`): Parameterized
  URIs where `{note_id}` is passed as a function argument.
- **Tools** (`@mcp.tool()`): Actions the LLM can invoke to create, search, or
  delete notes.
"""

import json
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "Notes",
    instructions="Manage short study notes. Read notes via resources or modify them via tools.",
)

# Simple in-memory store pre-seeded with two notes for demonstration.
_NOTES: dict[str, dict[str, str]] = {
    "mcp-basics": {
        "title": "MCP Basics",
        "content": "MCP connects AI models to Tools (actions), Resources (data), and Prompts (templates).",
    },
    "transports": {
        "title": "MCP Transports",
        "content": "Use stdio for local subprocess servers and streamable-http for network/shared servers.",
    },
}


# ---------------------------------------------------------------------------
# Resources (read-only data addressed by URI)
# ---------------------------------------------------------------------------


@mcp.resource("notes://list", mime_type="application/json")
def list_notes_resource() -> str:
    """Return a JSON index of all available note IDs and titles."""
    summary = [
        {"id": note_id, "title": note["title"]}
        for note_id, note in _NOTES.items()
    ]
    return json.dumps(summary, indent=2)


@mcp.resource("notes://{note_id}", mime_type="text/plain")
def get_note_resource(note_id: str) -> str:
    """Read a specific note by its ID using a URI template (e.g. notes://mcp-basics)."""
    note = _NOTES.get(note_id)
    if not note:
        raise ValueError(f"Note '{note_id}' not found.")
    return f"# {note['title']}\n\n{note['content']}"


# ---------------------------------------------------------------------------
# Tools (model-invoked actions)
# ---------------------------------------------------------------------------


@mcp.tool()
def create_note(note_id: str, title: str, content: str) -> str:
    """Create or overwrite a note with the given ID, title, and content."""
    _NOTES[note_id] = {"title": title, "content": content}
    return f"Saved note '{note_id}' ({title})."


@mcp.tool()
def search_notes(query: str) -> list[dict[str, str]]:
    """Search notes whose title or content contains the query string (case-insensitive)."""
    q = query.lower()
    return [
        {"id": note_id, "title": note["title"], "content": note["content"]}
        for note_id, note in _NOTES.items()
        if q in note["title"].lower() or q in note["content"].lower()
    ]


@mcp.tool()
def delete_note(note_id: str) -> str:
    """Delete a note by its ID."""
    if note_id not in _NOTES:
        raise ValueError(f"Note '{note_id}' does not exist.")
    del _NOTES[note_id]
    return f"Deleted note '{note_id}'."


if __name__ == "__main__":
    mcp.run(transport="stdio")
