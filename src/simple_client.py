import asyncio
from fastmcp import Client

client = Client("simple_server.py")


async def print_tool_list() -> None:
    async with client:
        for tool in await client.list_tools(): 
            print("Инструмент {} - {}\nСигнатура: {}\n\n".format(tool.name, tool.description, tool.inputSchema))

async def call_add() -> None:
    async with client:
        result = await client.call_tool("add", {"a": 42, "b": 12})
        print(result)

async def main() -> None:
    await print_tool_list()
    await call_add()

asyncio.run(main())