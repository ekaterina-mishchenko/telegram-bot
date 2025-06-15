from typing import List, Optional

from telegram_bot_pagination import InlineKeyboardPaginator
from telebot.types import Message, CallbackQuery

from loader import bot


user_list: Optional[List[str]] = None


@bot.callback_query_handler(
    func=lambda callback_query: callback_query.data.split("#")[0] == "page"
)
def bot_paginator_callback(callback_query: CallbackQuery) -> None:
    """
    Обрабатывает callback-запрос для пагинации данных.
    Извлекает номер страницы из callback_data, удаляет текущее сообщение и вызывает функцию пагинации.
    :param callback_query: Callback-запрос пользователя с данными о нажатой кнопке.
    :type callback_query: CallbackQuery
    :return: None
    """
    page = int(callback_query.data.split("#")[1])
    bot.delete_message(
        callback_query.message.chat.id, callback_query.message.message_id
    )
    get_bot_paginator(callback_query.message, user_list, page)


def get_bot_paginator(message: Message, any_list: List[str], page: int = 1) -> None:
    """
    Отправляет сообщение с данными и инлайн-пагинацией.
    :param message: Сообщение, куда будет отправлен пагинатор.
    :type message: Message
    :param any_list: Список данных для отображения.
    :type any_list: List[str]
    :param page: Номер текущей страницы (по умолчанию 1).
    :type page: int
    :return: None
    """
    global user_list
    user_list = any_list
    paginator = InlineKeyboardPaginator(
        len(user_list), current_page=page, data_pattern="page#{page}"
    )

    bot.send_message(
        message.chat.id,
        user_list[page - 1],
        reply_markup=paginator.markup,
        parse_mode="Markdown",
    )
