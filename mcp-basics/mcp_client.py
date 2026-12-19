import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = Path(__file__).parent / "bugs_server.py"

CALLS = [
    ("get_bug", {"bug_id": "BUG-103"}),
    ("get_bug", {"bug_id": "BUG-999"}),
    ("get_bug", {}),
    ("list_bugs", {"status": "Open"}),
]


async def main():
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("Tools found:", [t.name for t in tools.tools])

            for name, args in CALLS:
                result = await session.call_tool(name, args)
                print(f"\n{name} {args}")
                print("  isError:", result.isError)
                for item in result.content:
                    print("  ", item.text)


asyncio.run(main())
