from telebot.types import CallbackQuery

from keyboards.inline.inline_buttons import (
    button_for_input_info,
    button_for_input_info_or_finish,
)
from keyboards.inline.hotels_paginator import get_hotels_paginator
from keyboards.reply.reply_buttons import (
    buttons_to_select_event_weather_new_search_finish,
)

from api.api_hotels import distance_from_city_centre
from loader import bot


@bot.callback_query_handler(
    func=lambda callback_query: callback_query.data == "/best_deal"
)
def handle_best_deal_callback(callback_query: CallbackQuery) -> None:
    bot.send_message(
        callback_query.from_user.id,
        "Выполняю поиск отелей, находящихся ближе всего к центру города",
    )

    try:
        with bot.retrieve_data(
            callback_query.from_user.id, callback_query.message.chat.id
        ) as data:
            city = data["city"]
            check_in_date = data["check_in_date"]
            check_out_date = data["check_out_date"]
            guests_number = data["guests_number"]
            rooms_number = data["rooms_number"]
            min_price = data["min_price"]
            max_price = data["max_price"]

        hotels_list = distance_from_city_centre(
            city,
            check_in_date,
            check_out_date,
            guests_number,
            rooms_number,
            min_price,
            max_price,
        )

        if isinstance(hotels_list, list):
            get_hotels_paginator(callback_query.message, hotels_list)

            bot.send_message(
                callback_query.from_user.id,
                "Далее выберите действие",
                reply_markup=buttons_to_select_event_weather_new_search_finish(),
            )
        else:
            bot.send_message(
                callback_query.from_user.id,
                f"{hotels_list}\nПопробуйте еще раз!",
                reply_markup=button_for_input_info_or_finish(),
            )

    except KeyError:
        bot.send_message(
            callback_query.from_user.id,
            "Введите информацию для поиска",
            reply_markup=button_for_input_info(),
        )
