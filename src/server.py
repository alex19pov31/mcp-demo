from fastmcp import FastMCP
from routes.filesystem_mcp import setup_filesystem_mcp
from routes.command_mcp import setup_command_mcp
from routes.currency_mcp import setup_currency_mcp

if __name__ == "__main__":
    # Создаем экземпляр сервера
    server = FastMCP("Demo MCP Server")
    setup_filesystem_mcp(server)
    setup_command_mcp(server)
    setup_currency_mcp(server)
    server.run(transport="http", port=8000, host="0.0.0.0")