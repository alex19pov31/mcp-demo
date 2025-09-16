# MCP Server Demo Project

Демонстрационный проект работы с Model Context Protocol (MCP) серверами на Python.

## 📁 Структура проекта

```
src/
├── agent.py              # Агент LangChain с поддержкой MCP серверов
├── server.py             # MCP сервер с HTTP транспортом
├── server_stdio.py       # MCP сервер с stdio транспортом
├── simple_client.py      # Простой клиент для тестирования
├── simple_server.py      # Простой сервер для тестирования
└── routes/               # MCP утилиты и ресурсы
    ├── command_mcp.py    # Утилиты для выполнения команд
    ├── currency_mcp.py   # Утилиты для работы с валютами
    └── filesystem_mcp.py # Утилиты для работы с файловой системой
```

## 🚀 Быстрый старт

### Установка зависимостей

```bash
pip install -r requirements.txt
```

### Запуск MCP сервера с HTTP транспортом

```bash
python src/server.py
```

Сервер будет доступен по адресу: `http://localhost:8000/mcp`

### Запуск MCP сервера с stdio транспортом

```bash
python src/server_stdio.py
```

### Запуск агента с поддержкой MCP

```bash
python src/agent.py
```

## 🔧 Компоненты проекта

### 1. MCP Серверы

#### `src/server.py` - HTTP транспорт
- Использует FastMCP для создания сервера
- Поддерживает три типа утилит: файловая система, команды, валюта
- Запускается на порту 8000

#### `src/server_stdio.py` - stdio транспорт
- Аналогичный функционал, но с stdio транспортом
- Подходит для интеграции с IDE и другими инструментами

### 2. MCP Утилиты (`src/routes/`)

#### `filesystem_mcp.py`
- `list_directory_resource()` - список содержимого директории
- `get_file_info_resource()` - информация о файле/директории  
- `read_file_content_resource()` - чтение содержимого файла
- `get_directory_tree_resource()` - построение дерева директорий

#### `command_mcp.py`
- `execute_command()` - выполнение консольных команд
- `execute_command_with_input()` - выполнение команд с stdin
- `list_available_commands()` - список доступных команд
- `open_web_page()` - открытие веб-страниц в браузере

#### `currency_mcp.py`
- `actual_currency_rate()` - текущий курс валюты
- `currency_rate()` - курс валюты на указанную дату
- Использует данные ЦБ РФ

### 3. Агент LangChain (`src/agent.py`)

Интеллектуальный агент с поддержкой MCP серверов:
- Использует модель Qwen Coder 1.7B
- Поддерживает цепочки вызовов инструментов
- Имеет встроенную систему памяти
- Работает в интерактивном режиме

## 🛠️ Использование

### Подключение к MCP серверу

Агент использует `MultiServerMCPClient` для подключения:

```python
client = MultiServerMCPClient({
    "filesystem": {
        "transport": "streamable_http",
        "url": "http://localhost:8000/mcp",
    }
})
```

### Доступные инструменты

После подключения доступны все инструменты сервера:

```python
tools = await client.get_tools()
tools += await client.get_resources("filesystem")
```

### Примеры запросов к агенту

```
>>> Какие файлы есть в текущей директории?
>>> Какой сегодня курс доллара?
>>> Выполни команду 'ls -la'
```

## 🔌 Интеграция

Проект поддерживает интеграцию с:
- **LangChain** - через `langchain_mcp_adapters`
- **Ollama** - локальные LLM модели
- **FastMCP** - быстрая реализация MCP сервера
- **Любые MCP-совместимые клиенты**

## ⚙️ Настройка

### Модель LLM

В `src/agent.py` можно изменить используемую модель:

```python
llm = ChatOllama(
    model="qwen3:1.7b",  # Измените на нужную модель
    temperature=0.8,
    reasoning=True
)
```

### MCP серверы

Добавьте новые серверы в конфигурацию клиента:

```python
client = MultiServerMCPClient({
    "filesystem": {"transport": "streamable_http", "url": "http://localhost:8000/mcp"},
    "другой_сервер": {"transport": "stdio", "command": "python other_server.py"}
})
```

## 🐛 Отладка

Для отладки используйте простые клиенты:
- `src/simple_client.py` - тестирование подключения
- `src/simple_server.py` - минимальный сервер

## 📝 Лицензия

MIT License - подробности в файле LICENSE

---

**Примечание**: Для работы проекта необходим установленный Ollama с моделью Qwen Coder или другой совместимой моделью.