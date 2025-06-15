from telebot.types import Message, CallbackQuery, ReplyKeyboardRemove
from datetime import date, timedelta

from states.user_states import EventsSearchStates
from api.api_events import api_events_search_request
from loader import bot
from keyboards.inline import calendar_handler
from keyboards.inline.bot_paginator import get_bot_paginator
from keyboards.inline.inline_buttons import button_for_event_search
from keyboards.reply.reply_buttons import (
    button_to_continue,
    reply_buttons_to_select_next_step,
)


@bot.message_handler(commands=["event_search"])
def bot_event_search(message: Message) -> None:
    """
    Хэндлер для команды "/event_search" для ввода информации для поиска.
    Переводит пользователя в состояние ввода названия города.
    :param message: Сообщение пользователя, содержащее команду.
    :type message: Message
    :return: None
    """
    bot.set_state(message.from_user.id, EventsSearchStates.city_name, message.chat.id)
    bot.send_message(message.from_user.id, "Введите название города.")


@bot.callback_query_handler(
    func=lambda callback_query: callback_query.data == "/event_search"
)
def handle_event_search_callback(callback_query: CallbackQuery) -> None:
    """
    Обрабатывает callback-запрос с командой "/event_search" для ввода информации для поиска.
    Переводит пользователя в состояние ввода названия города.
    :param callback_query: Callback-запрос пользователя.
    :type callback_query: CallbackQuery
    :return: None
    """
    bot.set_state(
        callback_query.from_user.id,
        EventsSearchStates.city_name,
        callback_query.message.chat.id,
    )
    bot.send_message(
        callback_query.from_user.id,
        "Введите название города.",
    )


@bot.message_handler(state=EventsSearchStates.city_name)
def get_city_name(message: Message) -> None:
    """
    Обрабатывает ввод названия города и проверяет его корректность.
    Переводит пользователя в состояние ввода начальной даты периода поиска.
    :param message: Сообщение пользователя, содержащее название города.
    :type message: Message
    :return: None
    """
    if message.text.isalpha():

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["city_name"] = message.text

        bot.set_state(
            message.from_user.id, EventsSearchStates.start_date, message.chat.id
        )
        bot.send_message(
            message.from_user.id,
            "Выберите начальную дату периода поиска, затем нажмите на кнопку для продолжения.",
            reply_markup=button_to_continue(),
        )

        calendar_handler.show_calendar(
            message, min_date=date.today(), max_date=date.today() + timedelta(days=365)
        )

    else:
        bot.send_message(
            message.from_user.id, "Название города не может содержать цифры."
        )


@bot.message_handler(state=EventsSearchStates.start_date)
def get_start_date(message: Message) -> None:
    """
    Обрабатывает ввод начальной даты периода поиска и проверяет его корректность.
    Переводит пользователя в состояние ввода конечной даты периода поиска.
    :param message: Сообщение пользователя, содержащее начальную дату периода поиска.
    :type message: Message
    :return: None
    """
    user_start_date = calendar_handler.selected_date

    if user_start_date:

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["start_date"] = user_start_date

        bot.set_state(
            message.from_user.id, EventsSearchStates.end_date, message.chat.id
        )
        bot.send_message(
            message.from_user.id,
            "Выберите конечную дату периода поиска, затем нажмите на кнопку для продолжения",
            reply_markup=button_to_continue(),
        )

        calendar_handler.show_calendar(
            message, min_date=date.today(), max_date=date.today() + timedelta(days=365)
        )

    else:
        bot.send_message(
            message.from_user.id, "Вы не выбрали дату начала периода поиска."
        )


@bot.message_handler(state=EventsSearchStates.end_date)
def get_end_date(message: Message) -> None:
    """
    Обрабатывает ввод конечной даты периода поиска и проверяет его корректность (корректность временного интервала).
    Сбрасывает состояние пользователя. Результаты поиска выводит через пагинацию.
    :param message: Сообщение пользователя, содержащее конечную дату периода поиска.
    :type message: Message
    :return: None
    """
    user_end_date = calendar_handler.selected_date

    if user_end_date:

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:

            if data["start_date"] < user_end_date:
                data["end_date"] = user_end_date

                bot.set_state(
                    message.from_user.id,
                    None,
                    message.chat.id,
                )
                bot.send_message(
                    message.from_user.id,
                    "Начинаю поиск...",
                    reply_markup=ReplyKeyboardRemove(),
                )
                events_list = api_events_search_request(
                    data["city_name"], data["start_date"], data["end_date"]
                )

                if isinstance(events_list, list):
                    get_bot_paginator(message, events_list)

                    bot.send_message(
                        message.from_user.id,
                        "Выберите дальнейшее действие",
                        reply_markup=reply_buttons_to_select_next_step(),
                    )

                else:
                    bot.send_message(
                        message.from_user.id,
                        f"{events_list}\nПопробуйте еще раз!",
                        reply_markup=button_for_event_search(),
                    )

            else:
                bot.send_message(
                    message.from_user.id,
                    "Конечная дата не может быть раньше или совпадать с начальной датой.",
                )
                calendar_handler.show_calendar(
                    message,
                    min_date=date.today(),
                    max_date=date.today() + timedelta(days=365),
                )

    else:
        bot.send_message(message.from_user.id, "Вы не выбрали конечную дату.")
