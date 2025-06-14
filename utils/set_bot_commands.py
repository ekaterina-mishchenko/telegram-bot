from telebot.types import BotCommand
from telebot import TeleBot

from config_data.config import DEFAULT_COMMANDS, CUSTOM_COMMANDS


def set_default_commands(bot: TeleBot) -> None:
    """
    Устанавливает стандартные команды бота.
    :param bot: Экземпляр бота, для которого будут установлены команды.
    :type bot: TeleBot
    :return: None
    """
    bot.set_my_commands([BotCommand(*i) for i in DEFAULT_COMMANDS])


def set_custom_commands(bot: TeleBot) -> None:
    """
    Устанавливает пользовательские команды бота.
    :param bot: Экземпляр бота, для которого будут установлены команды.
    :type bot: TeleBot
    :return: None
    """
    bot.set_my_commands([BotCommand(*i) for i in CUSTOM_COMMANDS])
