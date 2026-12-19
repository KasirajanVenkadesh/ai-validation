import json
from pathlib import Path

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("bug-tracker")

DATA_FILE = Path(__file__).parent.parent / "tool-calling" / "bugs.json"


def load_bugs():
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


@mcp.tool()
def get_bug(bug_id: str) -> dict:
    """Get one bug by its ID, for example BUG-103."""
    for bug in load_bugs():
        if bug["id"] == bug_id:
            return bug
    raise ValueError(f"Bug {bug_id} not found")


@mcp.tool()
def list_bugs(status: str = "") -> list:
    """List bugs. Optionally filter by status: Open, In Progress or Closed."""
    bugs = load_bugs()
    if status:
        bugs = [b for b in bugs if b["status"].lower() == status.lower()]
    return bugs


if __name__ == "__main__":
    mcp.run()