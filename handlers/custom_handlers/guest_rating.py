from telebot.types import CallbackQuery

from api.api_hotels import best_reviewed_first
from loader import bot
from keyboards.inline.inline_buttons import button_for_input_info
from keyboards.inline.bot_paginator import get_bot_paginator
from keyboards.reply.reply_buttons import (
    reply_buttons_to_select_next_step,
)


@bot.callback_query_handler(
    func=lambda callback_query: callback_query.data == "/guest_rating"
)
def handle_guest_rating_callback(callback_query: CallbackQuery) -> None:
    """
    Обрабатывает callback-запрос с командой "/guest_rating" для поиска самых популярных отелей.
    1. Проверяет, что пользователь ввел все необходимые данные для поиска.
    2. Вызывает функцию поиска best_reviewed_first с этими параметрами.
    3. Если найден список отелей, запускает пагинатор для их отображения и предлагает выбрать следующее действие.
    4. Если поиск не дал результата или возникла ошибка, предлагает ввести информацию заново.
    5. Если данных для поиска нет (KeyError), просит пользователя сначала ввести всю необходимую информацию.
    :param callback_query: Callback-запрос пользователя.
    :type callback_query: CallbackQuery
    :return: None
    :raise KeyError: Если пользователь ввел команду при отсутствии данных для поиска.
    """
    bot.send_message(
        callback_query.from_user.id, "Выполняю поиск самых популярных отелей"
    )

    try:
        with bot.retrieve_data(
            callback_query.from_user.id, callback_query.message.chat.id
        ) as data:
            city_name = data["city_name"]
            check_in_date = data["check_in_date"]
            check_out_date = data["check_out_date"]
            guests_number = data["guests_number"]
            rooms_number = data["rooms_number"]
            min_price = data["min_price"]
            max_price = data["max_price"]

        hotels_list = best_reviewed_first(
            city_name,
            check_in_date,
            check_out_date,
            guests_number,
            rooms_number,
            min_price,
            max_price,
            callback_query.from_user.id,
        )

        if isinstance(hotels_list, list):
            get_bot_paginator(callback_query.message, hotels_list)

            bot.send_message(
                callback_query.from_user.id,
                "Выберите дальнейшее действие",
                reply_markup=reply_buttons_to_select_next_step(),
            )
        else:
            bot.send_message(
                callback_query.from_user.id,
                f"{hotels_list}\nПопробуйте еще раз!",
                reply_markup=button_for_input_info(),
            )

    except KeyError:
        bot.send_message(
            callback_query.from_user.id,
            "Введите информацию для поиска",
            reply_markup=button_for_input_info(),
        )
