"""
Файл, предназначенный для инициализации экземпляра Telegram-бота.

Функционал:
- Использование TeleBot из pyTelegramBotAPI для взаимодействия с Telegram Bot API
- Использование StateMemoryStorage (памяти в оперативной памяти) для хранения состояний пользователей
- Использование токена бота из файла конфигурации config_data.config

Экспортируемые объекты:
- bot: основной экземпляр бота
- storage: хранилище состояний пользователей
"""

from telebot import TeleBot
from telebot.storage import StateMemoryStorage

from config_data import config

storage = StateMemoryStorage()
bot = TeleBot(token=config.BOT_TOKEN, state_storage=storage)
