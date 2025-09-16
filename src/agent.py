import asyncio
import operator
from typing import Annotated, Sequence, TypedDict
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_ollama import ChatOllama
from langchain_mcp_adapters.client import MultiServerMCPClient
from datetime import date

class AgentState(TypedDict):
    """Состояние агента"""
    messages: Annotated[Sequence[BaseMessage], operator.add]

async def create_agent():
    """Создание диалогового агента с использованием LangGraph"""

    # Создаем агента с использованием LangGraph
    memory = MemorySaver()

    # Используем Qwen Coder как LLM
    llm = ChatOllama(
        model="qwen3:1.7b",
        temperature = 0.8,
        reasoning=True # вкл/откл размышления агента, c выключенным работает быстрее, но результат хуже
    )

    client = MultiServerMCPClient(
        {
            "filesystem": {
                "transport": "streamable_http",
                "url": "http://localhost:8000/mcp",
            }
        }
    )

    tools = await client.get_tools()
    tools += await client.get_resources("filesystem")

    system_promt_str: str = "Ты моя система. Ответь на мой вопрос исходя из доступных для тебя инструментов. Используй цепочки вызовов если необходимо."
    system_promt_str += "Сегодня - {fromatted_date}.".format(fromatted_date=date.today().strftime('%Y-%m-%d'))

    # Создаем реактивного агента
    # Для упрощения временно пустой список инструментов
    agent = create_react_agent(
        llm, 
        tools, 
        checkpointer=memory,
        prompt=system_promt_str,
    )

    return agent

# Основная функция для запуска агента
async def run_agent():
    """Запуск диалогового агента"""

    # Создаем агента
    agent = await create_agent()

    # Пример использования агента
    config = {"configurable": {"thread_id": "1"}}

    # Пример сообщения пользователя
    messages = [HumanMessage(content="Привет!")]
    messages: Sequence[BaseMessage] = []

    while (True):
        user_promt: HumanMessage = HumanMessage(content=input(">>> "))
        
        messages.append(user_promt)
        for step in agent.stream({"messages": messages}, stream_mode="values", config=config):
             async for step in agent.astream(
                {"messages": messages}, 
                config=config, 
                version="v1"
            ):
                match step:
                    case {"agent": {"messages": messages}}:
                        messages[-1].pretty_print()
                    case {"tools": {"messages": messages}}:
                        messages[-1].pretty_print()

asyncio.run(run_agent())