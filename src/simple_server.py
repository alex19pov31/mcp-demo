import asyncio
from fastmcp import FastMCP

# Создаем экземпляр сервера
server = FastMCP("math-server")

# Регистрируем инструмент (tool) с помощью декоратора
@server.tool()
async def add(a: int, b: int) -> str:
    """Складывает два числа A и B."""
    result = a + b
    return f"Результат сложения {a} и {b} равен {result}."

if __name__ == "__main__":
    server.run()