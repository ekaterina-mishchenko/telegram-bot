"""
Пакет default_handlers предоставляет обработчики стандартных команд бота:
- start: начало диалога с ботом
- input_information: ввод информации для поиска
- help: вывод перечня доступных команд
- history: вывод истории запросов
- finish: завершение диалога с ботом
"""

from . import start
from . import input_information
from . import help
from . import history
from . import finish


__all__ = [
    "start",
    "input_information",
    "help",
    "history",
    "finish",
]
