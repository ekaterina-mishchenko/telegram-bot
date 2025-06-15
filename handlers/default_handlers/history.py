from datetime import date
from typing import List

from telebot.types import Message, CallbackQuery, ReplyKeyboardRemove

from loader import bot
from states.user_states import HistoryStates
from database.models import UserDB, HotelDB
from keyboards.inline import calendar_handler
from keyboards.inline.inline_buttons import button_for_history
from keyboards.inline.bot_paginator import get_bot_paginator
from keyboards.reply.reply_buttons import (
    reply_buttons_to_select_next_step,
    button_to_continue,
    button_to_start,
)


@bot.message_handler(commands=["history"])
def bot_history(message: Message) -> None:
    """
    Хэндлер для команды "/history" для вывода истории запросов за выбранную пользователем дату.
    Проверяет, зарегистрирован ли пользователь в базе данных:
        - если не зарегистрирован — предлагает выполнить регистрацию через команду "/start"
        - если зарегистрирован:
            - переводит пользователя в состояние ввода даты, за которую выводить историю запросов
            - отправляет сообщение с инструкцией и кнопкой для продолжения
            - вызывает календарь для выбора даты с ограничениями по дате создания пользователя и текущей датой
    :param message: Сообщение пользователя, содержащее команду.
    :type message: Message
    :return: None
    """
    user_id = message.from_user.id
    user = UserDB.get_or_none(UserDB.user_id == user_id)

    if user is None:
        bot.send_message(
            user_id,
            "Вы еще не зарегистрированы. Введите команду /start.",
            reply_markup=button_to_start(),
        )
        return

    bot.set_state(user_id, HistoryStates.search_date, message.chat.id)
    bot.send_message(
        user_id,
        "Выберите дату, за которую необходимо вывести историю запросов, затем нажмите на кнопку для продолжения.",
        reply_markup=button_to_continue(),
    )

    calendar_handler.show_calendar(
        message, min_date=user.created_at, max_date=date.today()
    )


@bot.callback_query_handler(
    func=lambda callback_query: callback_query.data == "/history"
)
def handle_history_callback(callback_query: CallbackQuery) -> None:
    """
    Обрабатывает callback-запрос с командой "/history" для вывода истории запросов за выбранную пользователем дату.
    Проверяет, зарегистрирован ли пользователь в базе данных:
        - если не зарегистрирован — предлагает выполнить регистрацию через команду "/start"
        - если зарегистрирован:
            - переводит пользователя в состояние ввода даты, за которую выводить историю запросов
            - отправляет сообщение с инструкцией и кнопкой для продолжения
            - вызывает календарь для выбора даты с ограничениями по дате создания пользователя и текущей датой
    :param callback_query: Callback-запрос пользователя.
    :type callback_query: CallbackQuery
    :return: None
    """
    user_id = callback_query.from_user.id
    user = UserDB.get_or_none(UserDB.user_id == user_id)

    if user is None:
        bot.send_message(
            user_id,
            "Вы еще не зарегистрированы. Введите команду /start.",
            reply_markup=button_to_start(),
        )
        return

    bot.set_state(
        user_id,
        HistoryStates.search_date,
        callback_query.message.chat.id,
    )
    bot.send_message(
        user_id,
        "Выберите дату, за которую необходимо вывести историю запросов, затем нажмите на кнопку для продолжения.",
        reply_markup=button_to_continue(),
    )

    calendar_handler.show_calendar(
        callback_query.message, min_date=user.created_at, max_date=date.today()
    )


@bot.message_handler(state=HistoryStates.search_date)
def get_search_date(message: Message) -> None:
    """
    Обрабатывает ввод даты, за которую необходимо вывести историю запросов, и проверяет его корректность.
    Сбрасывает состояние пользователя.
    Выполняет запрос к базе данных для получения истории запросов за выбранную дату:
    - если история есть:
        - результаты выводит через пагинацию
        - отправляет сообщение с кнопками для дальнейших действий
    - если истории нет:
        - отправляет сообщение об отсутствии истории, убирает reply-клавиатуру
        - отправляет сообщение с inline-кнопкой для повторного выбора даты
    :param message: Сообщение пользователя, содержащее дату, за которую необходимо вывести историю запросов.
    :type message: Message
    :return: None
    """
    user_search_date = calendar_handler.selected_date
    user_id = message.from_user.id
    user = UserDB.get_or_none(UserDB.user_id == user_id)

    if user_search_date:

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["search_date"] = user_search_date

        bot.set_state(message.from_user.id, None, message.chat.id)

        hotels: List[HotelDB] = user.hotels.where(
            HotelDB.created_at == user_search_date
        )

        hotels_list = []
        hotels_list.extend(map(str, hotels))

        if hotels_list:

            get_bot_paginator(message, hotels_list)

            bot.send_message(
                message.from_user.id,
                "Выберите дальнейшее действие",
                reply_markup=reply_buttons_to_select_next_step(),
            )

        else:
            bot.send_message(
                message.from_user.id,
                f"За {user_search_date} нет истории запросов.",
                reply_markup=ReplyKeyboardRemove(),
            )
            bot.send_message(
                message.from_user.id,
                "Попробуйте еще раз!",
                reply_markup=button_for_history(),
            )

    else:
        bot.send_message(
            message.from_user.id,
            "Вы не выбрали дату.",
        )
