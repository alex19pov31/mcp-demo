"""
MCP Server for local filesystem operations
Этот сервер предоставляет доступ к локальной файловой системе через протокол MCP
"""
import os
import stat
from typing import Dict, Any
from datetime import datetime
from fastmcp import FastMCP, Context


def setup_filesystem_mcp(server: FastMCP):

    @server.tool
    def list_directory_resource(path: str) -> Dict[str, Any]:
        """
        Возвращает содержимое директории
        
        Args:
            path (str): Путь к директории
            
        Returns:
            Dict[str, Any]: Список элементов или ошибка
        """
        path = "./{}".format(path).replace('//','/', 1)
        return list_directory(path)


    @server.resource("file://{path}/info")
    def get_file_info_resource(path: str, ctx: Context) -> Dict[str, Any]:
        """
        Возвращает информацию о файле
        
        Args:
            path (str): Путь к файлу или директории
            
        Returns:
            Dict[str, Any]: Информация о файле/директории или ошибка
        """
        path = "./{}".format(path).replace('//','/', 1)
        return get_file_info(path)


    @server.resource("file://{path}/content")
    def read_file_content_resource(path: str, max_bytes: int = 1024*1024) -> Dict[str, Any]:
        """
        Возвращает содержимое файла
        
        Args:
            path (str): Путь к файлу
            max_bytes (int): Максимальное количество байт для чтения (по умолчанию 1MB)
            
        Returns:
            Dict[str, Any]: Содержимое файла или ошибка
        """
        path = "./{}".format(path).replace('//','/', 1)
        return read_file_content(path, max_bytes)


    @server.tool
    def get_directory_tree_resource(path: str, max_depth: int = 3) -> Dict[str, Any]:
        """
        Возвращает дерево директорий
        
        Args:
            path (str): Путь к директории
            max_depth (int): Максимальная глубина обхода (по умолчанию 3)
            
        Returns:
            Dict[str, Any]: Дерево директорий или ошибка
        """
        path = "./{}".format(path).replace('//','/', 1)
        return get_directory_tree(path, max_depth)


def get_file_info(path: str) -> Dict[str, Any]:
    """
    Получить информацию о файле или директории
    
    Args:
        path (str): Путь к файлу или директории
        
    Returns:
        Dict[str, Any]: Информация о файле/директории или ошибка
    """
    try:
        stat_result = os.stat(path)
        is_dir = stat.S_ISDIR(stat_result.st_mode)
        
        info = {
            "path": path,
            "name": os.path.basename(path),
            "is_directory": is_dir,
            "size": stat_result.st_size if not is_dir else 0,
            "created_time": datetime.fromtimestamp(stat_result.st_ctime).isoformat(),
            "modified_time": datetime.fromtimestamp(stat_result.st_mtime).isoformat(),
            "accessed_time": datetime.fromtimestamp(stat_result.st_atime).isoformat(),
            "permissions": oct(stat_result.st_mode)[-3:]
        }
        
        if not is_dir:
            info["extension"] = os.path.splitext(path)[1]
            
        return info
    except Exception as e:
        return {"error": str(e)}
    
def list_directory(path: str) -> Dict[str, Any]:
    """
    Получить список содержимого директории
    
    Эта функция позволяет получить список всех файлов и папок в указанной директории.
    Возвращает информацию о каждом элементе включая имя, тип, размер и даты.
    
    Args:
        path (str): Путь к директории
        
    Returns:
        Dict[str, Any]: Список элементов или ошибка
    """
    try:
        if not os.path.exists(path):
            return {"error": f"Path {path} does not exist"}
        
        if not os.path.isdir(path):
            return {"error": f"{path} is not a directory"}
            
        items = []
        for item in os.listdir(path):
            item_path = os.path.join(path, item)
            info = get_file_info(item_path)
            items.append(info)
            
        return {
            "path": path,
            "items": items
        }
    except Exception as e:
        return {"error": str(e)}

def read_file_content(path: str, max_bytes: int = 1024*1024) -> Dict[str, Any]:
    """
    Прочитать содержимое файла
    
    Эта функция читает содержимое текстового файла с ограничением по размеру.
    Используется для безопасного чтения файлов без переполнения памяти.
    
    Args:
        path (str): Путь к файлу
        max_bytes (int): Максимальное количество байт для чтения (по умолчанию 1MB)
        
    Returns:
        Dict[str, Any]: Содержимое файла или ошибка
    """
    try:
        if not os.path.exists(path):
            return {"error": f"File {path} does not exist"}
            
        if os.path.isdir(path):
            return {"error": f"{path} is a directory, not a file"}
            
        # Проверяем размер файла
        file_size = os.path.getsize(path)
        if file_size > max_bytes:
            return {"error": f"File {path} is too large ({file_size} bytes > {max_bytes} bytes)"}
            
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            
        return {
            "path": path,
            "size": file_size,
            "content": content
        }
    except Exception as e:
        return {"error": str(e)}

def get_directory_tree(path: str, max_depth: int = 3) -> Dict[str, Any]:
    """
    Получить дерево директорий до заданной глубины
    
    Эта функция рекурсивно строит дерево файловой системы до указанной глубины.
    Используется для получения иерархической структуры каталогов.
    
    Args:
        path (str): Путь к директории
        max_depth (int): Максимальная глубина обхода (по умолчанию 3)
        
    Returns:
        Dict[str, Any]: Дерево директорий или ошибка
    """
    def build_tree(current_path: str, current_depth: int = 0) -> Dict[str, Any]:
        if current_depth > max_depth:
            return {"error": "Maximum depth exceeded"}
            
        try:
            if not os.path.exists(current_path):
                return {"error": f"Path {current_path} does not exist"}
                
            if not os.path.isdir(current_path):
                return {"error": f"{current_path} is not a directory"}
                
            tree = {
                "path": current_path,
                "name": os.path.basename(current_path) or "/",
                "is_directory": True,
                "children": []
            }
            
            for item in os.listdir(current_path):
                item_path = os.path.join(current_path, item)
                item_info = get_file_info(item_path)
                
                if item_info["is_directory"]:
                    child_tree = build_tree(item_path, current_depth + 1)
                    if "error" not in child_tree:
                        tree["children"].append(child_tree)
                    else:
                        # Если есть ошибка, добавляем информацию о директории без детей
                        tree["children"].append({
                            "path": item_path,
                            "name": item,
                            "is_directory": True,
                            "error": child_tree["error"]
                        })
                else:
                    tree["children"].append(item_info)
                    
            return tree
        except Exception as e:
            return {"error": str(e)}
    
    return build_tree(path)