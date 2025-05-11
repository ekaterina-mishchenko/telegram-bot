from telebot.types import InlineKeyboardButton
from telegram_bot_pagination import InlineKeyboardPaginator

from loader import bot


user_list = None


@bot.callback_query_handler(func=lambda call: call.data.split("#")[0] == "page")
def hotels_paginator_callback(call):
    page = int(call.data.split("#")[1])
    bot.delete_message(call.message.chat.id, call.message.message_id)
    get_hotels_paginator(call.message, user_list, page)


def get_hotels_paginator(message, any_list, page=1):

    global user_list
    user_list = any_list
    paginator = InlineKeyboardPaginator(
        len(user_list), current_page=page, data_pattern="page#{page}"
    )

    paginator.add_after(
        InlineKeyboardButton("Like", callback_data="like#{}".format(page))
    )

    bot.send_message(
        message.chat.id,
        user_list[page - 1],
        reply_markup=paginator.markup,
        parse_mode="Markdown",
    )
