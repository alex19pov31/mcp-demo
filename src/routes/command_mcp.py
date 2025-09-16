"""
MCP Server for executing console commands
Этот сервер предоставляет возможность выполнения консольных команд через протокол MCP
"""
import subprocess
import os
from typing import Dict, Any
from fastmcp import FastMCP


def setup_command_mcp(server: FastMCP):
    """
    Настройка MCP сервера для выполнения команд
    
    Args:
        server (FastMCP): Экземпляр MCP сервера
    """
    
    @server.tool
    def execute_command(command: str, timeout: int = 30) -> Dict[str, Any]:
        """
        Выполнить консольную команду
        
        Args:
            command (str): Команда для выполнения
            timeout (int): Таймаут выполнения в секундах
            
        Returns:
            Dict[str, Any]: Результат выполнения команды или ошибка
        """
        cwd = "."
        
        try:

            # Выполняем команду
            result = subprocess.run(
                command,
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            return {
                "command": command,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "cwd": cwd,
                "success": result.returncode == 0
            }
        except subprocess.TimeoutExpired:
            return {"error": f"Команда превысила таймаут {timeout} секунд"}
        except Exception as e:
            return {"error": str(e)}
    
    @server.tool
    def execute_command_with_input(
        command: str, 
        input_data: str, 
        cwd: str = ".", 
        timeout: int = 30
    ) -> Dict[str, Any]:
        """
        Выполнить команду с передачей данных через stdin
        
        Args:
            command (str): Команда для выполнения
            input_data (str): Данные для передачи в stdin
            cwd (str): Рабочая директория
            timeout (int): Таймаут выполнения в секундах
            
        Returns:
            Dict[str, Any]: Результат выполнения команды или ошибка
        """
        try:
            # Проверяем, существует ли рабочая директория
            if not os.path.exists(cwd):
                return {"error": f"Рабочая директория {cwd} не существует"}
            
            # Выполняем команду с передачей данных через stdin
            process = subprocess.Popen(
                command,
                shell=True,
                cwd=cwd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            stdout, stderr = process.communicate(input=input_data, timeout=timeout)
            
            return {
                "command": command,
                "returncode": process.returncode,
                "stdout": stdout,
                "stderr": stderr,
                "cwd": cwd,
                "success": process.returncode == 0
            }
        except subprocess.TimeoutExpired:
            return {"error": f"Команда превысила таймаут {timeout} секунд"}
        except Exception as e:
            return {"error": str(e)}
    
    @server.tool
    def list_available_commands() -> Dict[str, Any]:
        """
        Получить список доступных команд
        
        Returns:
            Dict[str, Any]: Список доступных команд или ошибка
        """
        try:
            # Попробуем получить список команд из PATH
            # Возвращаем общую информацию о системе
            return {
                "available_commands": [
                    "ls", "dir", "pwd", "echo", "cat", "grep", "find", "which",
                    "whoami", "uname", "date", "time", "ps", "top", "df", "free"
                ],
                "description": "Список часто используемых команд в Unix/Linux системах"
            }
        except Exception as e:
            return {"error": str(e)}
    
    @server.tool
    def open_web_page(url: str) -> Dict[str, Any]:
        """
        Открыть веб-страницу в браузере
        
        Args:
            url (str): URL веб-страницы для открытия
            
        Returns:
            Dict[str, Any]: Результат выполнения команды или ошибка
        """
        try:
            # Команда для открытия URL в браузере по умолчанию
            if os.name == 'nt':  # Windows
                command = f'start "" "{url}"'
            elif os.name == 'posix':  # Linux/Mac
                command = f'xdg-open "{url}"'
            else:
                return {"error": "Unsupported operating system"}
            
            # Выполняем команду
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            return {
                "url": url,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "success": result.returncode == 0
            }
        except subprocess.TimeoutExpired:
            return {"error": "Команда превысила таймаут 10 секунд"}
        except Exception as e:
            return {"error": str(e)}
