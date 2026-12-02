"""Basic MCP server exposing arithmetic tools over stdio transport.

How FastMCP works here:
- `FastMCP("Math")` creates an MCP server named "Math".
- `@mcp.tool()` registers each Python function as an MCP Tool.
- Type hints (`a: float, b: float -> float`) are automatically converted into a
  JSON Schema so LLMs know what arguments to pass.
- Docstrings become the tool descriptions that the LLM reads to decide when to
  call each tool.
- `transport="stdio"` means the client spawns this script as a subprocess and
  exchanges newline-delimited JSON-RPC messages over stdin/stdout (no HTTP port).
"""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Math")


@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b


@mcp.tool()
def subtract(a: float, b: float) -> float:
    """Subtract b from a."""
    return a - b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


@mcp.tool()
def divide(a: float, b: float) -> float:
    """Divide a by b."""
    if b == 0:
        raise ValueError("Cannot divide by zero.")
    return a / b


@mcp.tool()
def modulo(a: float, b: float) -> float:
    """Return the remainder of a divided by b."""
    if b == 0:
        raise ValueError("Cannot modulo by zero.")
    return a % b


@mcp.tool()
def power(base: float, exponent: float) -> float:
    """Raise base to the power of exponent."""
    return base**exponent


if __name__ == "__main__":
    mcp.run(transport="stdio")
