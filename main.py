"""
Файл, предназначенный для инициализации и запуска Telegram-бота.

Функционал:
- Создание таблиц в базе данных
- Инициализация бота с кастомным фильтром состояний пользователей (StateFilter)
- Установка стандартных и пользовательских команд бота
- Регистрация обработчиков (импорт handlers)
- Подключение к базе данных через peewee
- Запуск бесконечного цикла обработки входящих сообщений (infinity_polling)
"""

from telebot.custom_filters import StateFilter

from utils.set_bot_commands import set_default_commands, set_custom_commands
from database.models import create_models
from loader import bot
import handlers  # noqa


if __name__ == "__main__":
    create_models()
    bot.add_custom_filter(StateFilter(bot))
    set_default_commands(bot)
    set_custom_commands(bot)
    bot.infinity_polling()
