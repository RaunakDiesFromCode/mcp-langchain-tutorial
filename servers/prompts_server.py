"""MCP server demonstrating reusable Prompts (`@mcp.prompt()`).

Why use MCP Prompts?
- Prompts are server-defined, parameterized templates that clients or users can
  discover and load on demand (e.g., slash commands or workflow starters).
- Instead of duplicating prompt text across every client app, you centralize
  your best prompts on an MCP server.
"""

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base

mcp = FastMCP("Prompts")


@mcp.prompt()
def explain_concept(topic: str, audience: str = "beginner") -> str:
    """Generate a prompt asking the LLM to explain a technical topic clearly."""
    return (
        f"Explain '{topic}' for a {audience} developer.\n"
        "Include:\n"
        "1. A one-sentence plain-English summary.\n"
        "2. A small concrete example.\n"
        "3. One common pitfall to avoid."
    )


@mcp.prompt()
def code_review(code: str, language: str = "python") -> list[base.Message]:
    """Return a multi-turn prompt template for reviewing a snippet of code."""
    return [
        base.UserMessage(
            f"Please review the following {language} code for bugs, readability, "
            f"and edge cases:\n\n```{language}\n{code}\n```"
        ),
        base.AssistantMessage(
            "I will inspect the code carefully and organize my feedback into "
            "Correctness, Readability, and Suggested Improvements."
        ),
    ]


@mcp.prompt()
def debug_error(error_message: str, context: str = "") -> str:
    """Create a structured debugging prompt from an error message."""
    extra = f"\nAdditional context:\n{context}\n" if context else ""
    return (
        f"I encountered this error:\n```\n{error_message}\n```\n"
        f"{extra}"
        "What is the most likely root cause, and how do I fix it step by step?"
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
