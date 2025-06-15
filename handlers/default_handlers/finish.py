from telebot.types import Message, CallbackQuery

from loader import bot


@bot.message_handler(commands=["finish"])
def bot_finish(message: Message) -> None:
    """
    Хэндлер для команды "/finish" для завершения диалога с ботом.
    Сбрасывает состояние пользователя и отправляет прощальное сообщение.
    :param message: Сообщение пользователя, содержащее команду.
    :type message: Message
    :return: None
    """
    bot.delete_state(message.from_user.id, message.chat.id)
    bot.reply_to(message, f"{message.from_user.first_name}, счастливого путешествия!")


@bot.callback_query_handler(
    func=lambda callback_query: callback_query.data == "/finish"
)
def handle_finish_callback(callback_query: CallbackQuery) -> None:
    """
    Обрабатывает callback-запрос с командой "/finish" для завершения диалога с ботом.
    Сбрасывает состояние пользователя и отправляет прощальное сообщение.
    :param callback_query: Callback-запрос пользователя.
    :type callback_query: CallbackQuery
    :return: None
    """
    bot.delete_state(callback_query.from_user.id, callback_query.message.chat.id)
    bot.send_message(
        callback_query.from_user.id,
        f"{callback_query.from_user.first_name}, счастливого путешествия!",
    )
