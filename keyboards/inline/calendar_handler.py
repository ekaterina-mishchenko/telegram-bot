from datetime import date
from typing import Optional

from telegram_bot_calendar import DetailedTelegramCalendar, LSTEP
from telebot.types import Message, CallbackQuery

from loader import bot


selected_date: Optional[date] = None
calendar_min_date: Optional[date] = None
calendar_max_date: Optional[date] = None


def show_calendar(message: Message, min_date: date, max_date: date) -> None:
    """
    Отправляет интерактивный календарь для выбора даты:
    1. Создает календарь с ограничением на выбор даты
    2. Отправляет сообщение с календарем и подписью текущего шага (день/месяц/год)
    3. Сохраняет начальную и конечную дату временного диапазона в глобальные переменные
        calendar_min_date и calendar_max_date соответственно
    :param message: Сообщение, куда будет отправлен календарь.
    :type message: Message
    :param min_date: Начальная дата временного диапазона.
    :type min_date: date
    :param max_date: Конечная дата временного диапазона.
    :type max_date: date
    :return: None
    """
    global selected_date, calendar_min_date, calendar_max_date
    calendar_min_date = min_date
    calendar_max_date = max_date
    calendar, step = DetailedTelegramCalendar(
        min_date=calendar_min_date, max_date=calendar_max_date, locale="ru"
    ).build()
    bot.send_message(message.chat.id, f"{LSTEP[step]}", reply_markup=calendar)


@bot.callback_query_handler(func=DetailedTelegramCalendar.func())
def calendar_callback(callback_query: CallbackQuery) -> None:
    """
    Обрабатывает взаимодействие с календарем:
    1. Обрабатывает данные календаря
    2. Если дата не выбрана (пользователь на этапе выбора) - обновляет интерфейс
    3. При полном выборе даты:
       - Обновляет сообщение с выбранной датой
       - Сохраняет дату в глобальную переменную selected_date
    :param callback_query: Callback-запрос пользователя с данными о нажатой кнопке.
    :type callback_query: CallbackQuery
    :return: None
    """
    global selected_date, calendar_min_date, calendar_max_date
    result, key, step = DetailedTelegramCalendar(
        min_date=calendar_min_date, max_date=calendar_max_date, locale="ru"
    ).process(callback_query.data)

    if not result and key:
        bot.edit_message_text(
            f"{LSTEP[step]}",
            callback_query.message.chat.id,
            callback_query.message.message_id,
            reply_markup=key,
        )

    elif result:
        bot.edit_message_text(
            f"{result}",
            callback_query.message.chat.id,
            callback_query.message.message_id,
        )
        selected_date = result
