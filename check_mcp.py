import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters, stdio_client

server = StdioServerParameters(
    command=sys.executable, args=[str(Path(__file__).parent / "mcp_server.py")]
)


async def main():
    async with Client(stdio_client(server)) as client:
        tools = await client.list_tools()
        print("Tools:", [t.name for t in tools.tools])

        spend = await client.call_tool("get_vendor_spend", {"vendor_id": "V018"})
        print("Spend:", spend.structured_content["result"])

        found = await client.call_tool(
            "search_contracts", {"question": "late payment penalty", "vendor_id": "V018"}
        )
        print("Contract:", found.structured_content["result"][0])


asyncio.run(main())