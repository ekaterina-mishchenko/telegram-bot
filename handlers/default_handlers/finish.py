from telebot.types import Message, CallbackQuery

from loader import bot


@bot.message_handler(commands=["finish"])
def bot_finish(message: Message):
    bot.delete_state(message.from_user.id, message.chat.id)
    bot.reply_to(message, f"{message.from_user.full_name}, счастливого путешествия!")


@bot.callback_query_handler(
    func=lambda callback_query: callback_query.data == "/finish"
)
def handle_finish_callback(callback_query: CallbackQuery) -> None:
    bot.send_message(
        callback_query.from_user.id,
        f"{callback_query.from_user.full_name}, счастливого путешествия!",
    )
