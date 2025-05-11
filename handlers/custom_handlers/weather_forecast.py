from telebot.types import Message, CallbackQuery

from keyboards.inline.inline_buttons import button_for_weather
from keyboards.inline.weather_paginator import get_weather_paginator
from keyboards.reply.reply_buttons import (
    buttons_to_select_event_weather_new_search_finish,
)

from states.user_states import SearchStates
from api.api_weather import api_weather_forecast_request
from loader import bot


@bot.message_handler(commands=["weather_forecast"])
def bot_weather_forecast(message: Message) -> None:

    bot.set_state(message.from_user.id, SearchStates.city_name, message.chat.id)
    bot.send_message(
        message.from_user.id, f"{message.from_user.full_name}, введите название города:"
    )


@bot.callback_query_handler(
    func=lambda callback_query: callback_query.data == "/weather_forecast"
)
def handle_weather_forecast_callback(callback_query: CallbackQuery) -> None:
    bot.set_state(
        callback_query.from_user.id,
        SearchStates.city_name,
        callback_query.message.chat.id,
    )
    bot.send_message(
        callback_query.from_user.id,
        f"{callback_query.from_user.full_name}, введите название города:",
    )


@bot.message_handler(state=SearchStates.city_name)
def get_city_name(message: Message) -> None:
    if message.text.isalpha():

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["city_name"] = message.text

        bot.set_state(message.from_user.id, SearchStates.days, message.chat.id)
        bot.send_message(
            message.from_user.id,
            "На какое количество дней хотите получить прогноз: 3, 5, 7, 10, 15.",
        )

    else:
        bot.send_message(
            message.from_user.id, "Название города не может содержать цифры."
        )


@bot.message_handler(state=SearchStates.days)
def get_days(message: Message) -> None:

    try:
        days = int(message.text)

        if days not in [3, 5, 7, 10, 15]:
            raise ValueError

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["days"] = days

            bot.set_state(message.from_user.id, None, message.chat.id)
            days_weather_list = api_weather_forecast_request(
                data["city_name"], data["days"]
            )

            if isinstance(days_weather_list, list):
                get_weather_paginator(message, days_weather_list)

                bot.send_message(
                    message.from_user.id,
                    "Далее выберите действие",
                    reply_markup=buttons_to_select_event_weather_new_search_finish(),
                )

            else:
                bot.send_message(
                    message.from_user.id,
                    f"{days_weather_list}\nПопробуйте еще раз!",
                    reply_markup=button_for_weather(),
                )

    except ValueError:
        bot.send_message(
            message.from_user.id,
            "Прогноз погоды можно узнать на 3 / 5 / 7 / 10 / 15 дней. Введите необходимое число.",
        )
