from telebot.types import Message

from config_data.config import DEFAULT_COMMANDS, CUSTOM_COMMANDS
from loader import bot


@bot.message_handler(commands=["help"])
def bot_help(message: Message):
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
