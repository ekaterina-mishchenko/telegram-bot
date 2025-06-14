from telebot.types import Message, CallbackQuery

from config_data.config import DEFAULT_COMMANDS, CUSTOM_COMMANDS
from loader import bot


@bot.message_handler(commands=["help"])
def bot_help(message: Message) -> None:
    """
    Хэндлер для команды "/help" для вывода перечня доступных команд.
    Сбрасывает состояние пользователя и отправляет список доступных стандартных и пользовательских команд.
    Стандартные команды всегда доступны, а пользовательские (команды для поиска отелей) становятся доступны
    только после ввода необходимой информации.
    :param message: Сообщение пользователя, содержащее команду.
    :type message: Message
    :return: None
    """
    bot.delete_state(message.from_user.id, message.chat.id)
    text1 = [f"/{command} - {desk}" for command, desk in DEFAULT_COMMANDS]
    text2 = [f"/{command} - {desk}" for command, desk in CUSTOM_COMMANDS]
    text = (
        f"Стандартные команды:\n\n"
        f"{"\n".join(text1)}\n\n"
        f"Пользовательские команды\n"
        f"(команды по поиску отелей доступны только после ввода информации):\n\n"
        f"{"\n".join(text2)}"
    )

    bot.reply_to(message, text)


@bot.callback_query_handler(func=lambda callback_query: callback_query.data == "/help")
def handle_help_callback(callback_query: CallbackQuery) -> None:
    """
    Обрабатывает callback-запрос с командой "/help" для вывода перечня доступных команд.
    Сбрасывает состояние пользователя и отправляет список доступных стандартных и пользовательских команд.
    Стандартные команды всегда доступны, а пользовательские (команды для поиска отелей) становятся доступны
    только после ввода необходимой информации.
    :param callback_query: Callback-запрос пользователя.
    :type callback_query: CallbackQuery
    :return: None
    """
    bot.delete_state(callback_query.from_user.id, callback_query.message.chat.id)
    text1 = [f"/{command} - {desk}" for command, desk in DEFAULT_COMMANDS]
    text2 = [f"/{command} - {desk}" for command, desk in CUSTOM_COMMANDS]
    text = (
        f"Стандартные команды:\n\n"
        f"{"\n".join(text1)}\n\n"
        f"Пользовательские команды\n"
        f"(команды по поиску отелей доступны только после ввода информации):\n\n"
        f"{"\n".join(text2)}"
    )

    bot.send_message(callback_query.from_user.id, text)
