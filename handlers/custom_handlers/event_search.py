from telebot.types import Message

from loader import bot


@bot.message_handler(commands=["event_search"])
def bot_event_search(message: Message):
    pass
