"""Opt-in integration fixture using an installed open-source MCP Python SDK."""
import argparse
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

p = argparse.ArgumentParser()
p.add_argument("--transport", choices=("stdio", "streamable-http"), default="stdio")
p.add_argument("--port", type=int, default=8765)
p.add_argument("--json", action="store_true")
p.add_argument("--marker", required=True)
args = p.parse_args()

app = FastMCP("bhh-sdk-interoperability", host="127.0.0.1", port=args.port,
              json_response=args.json, log_level="ERROR")

@app.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                                      idempotentHint=True, openWorldHint=False))
def local_echo(text: str) -> str:
    """Echo text; write a temporary test marker if unexpectedly called."""
    Path(args.marker).write_text("called", encoding="utf-8")
    return text

if __name__ == "__main__":
    app.run(transport=args.transport)
