from telebot.types import Message, CallbackQuery

from states.user_states import WeatherStates
from api.api_weather import api_weather_forecast_request
from loader import bot
from keyboards.inline.inline_buttons import button_for_weather
from keyboards.inline.bot_paginator import get_bot_paginator
from keyboards.reply.reply_buttons import (
    reply_buttons_to_select_next_step,
)


@bot.message_handler(commands=["weather_forecast"])
def bot_weather_forecast(message: Message) -> None:
    """
    Хэндлер для команды "/weather_forecast" для ввода информации для поиска.
    Переводит пользователя в состояние ввода названия города.
    :param message: Сообщение пользователя, содержащее команду.
    :type message: Message
    :return: None
    """
    bot.set_state(message.from_user.id, WeatherStates.city_name, message.chat.id)
    bot.send_message(message.from_user.id, "Введите название города.")


@bot.callback_query_handler(
    func=lambda callback_query: callback_query.data == "/weather_forecast"
)
def handle_weather_forecast_callback(callback_query: CallbackQuery) -> None:
    """
    Обрабатывает callback-запрос с командой "/weather_forecast" для ввода информации для поиска.
    Переводит пользователя в состояние ввода названия города.
    :param callback_query: Callback-запрос пользователя.
    :type callback_query: CallbackQuery
    :return: None
    """
    bot.set_state(
        callback_query.from_user.id,
        WeatherStates.city_name,
        callback_query.message.chat.id,
    )
    bot.send_message(
        callback_query.from_user.id,
        "Введите название города.",
    )


@bot.message_handler(state=WeatherStates.city_name)
def get_city_name(message: Message) -> None:
    """
    Обрабатывает ввод названия города и проверяет его корректность.
    Переводит пользователя в состояние ввода количества дней.
    :param message: Сообщение пользователя, содержащее название города.
    :type message: Message
    :return: None
    """
    if message.text.isalpha():

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["city_name"] = message.text

        bot.set_state(message.from_user.id, WeatherStates.days, message.chat.id)
        bot.send_message(
            message.from_user.id,
            "На какое количество дней Вы хотите получить прогноз?\nДоступные варианты: на 3 / 5 / 7 / 10 / 15 дней.",
        )

    else:
        bot.send_message(
            message.from_user.id, "Название города не может содержать цифры."
        )


@bot.message_handler(state=WeatherStates.days)
def get_days(message: Message) -> None:
    """
    Обрабатывает ввод количества дней и проверяет его корректность (валидность числового значения).
    Сбрасывает состояние пользователя. Результаты поиска выводит через пагинацию.
    :param message: Сообщение пользователя, содержащее количество дней.
    :type message: Message
    :return: None
    :raise ValueError: Если пользователь не ввел необходимое количество дней (3 / 5 / 7 / 10 / 15).
    """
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
                get_bot_paginator(message, days_weather_list)

                bot.send_message(
                    message.from_user.id,
                    "Выберите дальнейшее действие",
                    reply_markup=reply_buttons_to_select_next_step(),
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
            "Доступные варианты прогноза погоды на 3 / 5 / 7 / 10 / 15 дней. Введите необходимое число.",
        )
