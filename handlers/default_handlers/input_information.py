from datetime import date, timedelta

from telebot.types import Message, CallbackQuery, ReplyKeyboardRemove

from states.user_states import HotelsSearchStates
from loader import bot
from database.models import UserDB
from keyboards.inline import calendar_handler, inline_buttons
from keyboards.reply.reply_buttons import button_to_continue, button_to_start


@bot.message_handler(commands=["input_information"])
def bot_input_info(message: Message) -> None:
    """
    Хэндлер для команды "/input_information" для ввода информации для поиска.
    Проверяет, зарегистрирован ли пользователь в базе данных:
        - если не зарегистрирован — предлагает выполнить регистрацию через команду "/start"
        - если зарегистрирован — переводит пользователя в состояние ввода названия города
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

    bot.set_state(user_id, HotelsSearchStates.city_name, message.chat.id)
    bot.send_message(user_id, "Введите название города.")


@bot.callback_query_handler(
    func=lambda callback_query: callback_query.data == "/input_information"
)
def handle_input_info_callback(callback_query: CallbackQuery) -> None:
    """
    Обрабатывает callback-запрос с командой "/input_information" для ввода информации для поиска.
    Проверяет, зарегистрирован ли пользователь в базе данных:
        - если не зарегистрирован — предлагает выполнить регистрацию через команду "/start"
        - если зарегистрирован — переводит пользователя в состояние ввода названия города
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
        HotelsSearchStates.city_name,
        callback_query.message.chat.id,
    )
    bot.send_message(user_id, "Введите название города.")


@bot.message_handler(state=HotelsSearchStates.city_name)
def get_city_name(message: Message) -> None:
    """
    Обрабатывает ввод названия города и проверяет его корректность.
    Переводит пользователя в состояние ввода даты заезда.
    :param message: Сообщение пользователя, содержащее название города.
    :type message: Message
    :return: None
    """
    if message.text.isalpha():

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["city_name"] = message.text

        bot.set_state(
            message.from_user.id, HotelsSearchStates.check_in_date, message.chat.id
        )
        bot.send_message(
            message.from_user.id,
            "Выберите дату заезда, затем нажмите на кнопку для продолжения.",
            reply_markup=button_to_continue(),
        )

        calendar_handler.show_calendar(
            message, min_date=date.today(), max_date=date.today() + timedelta(days=365)
        )

    else:
        bot.send_message(
            message.from_user.id, "Название города не может содержать цифры."
        )


@bot.message_handler(state=HotelsSearchStates.check_in_date)
def get_check_in_date(message: Message) -> None:
    """
    Обрабатывает ввод даты заезда и проверяет его корректность.
    Переводит пользователя в состояние ввода даты выезда.
    :param message: Сообщение пользователя, содержащее дату заезда.
    :type message: Message
    :return: None
    """
    user_check_in_date = calendar_handler.selected_date

    if user_check_in_date:

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["check_in_date"] = user_check_in_date

        bot.set_state(
            message.from_user.id, HotelsSearchStates.check_out_date, message.chat.id
        )
        bot.send_message(
            message.from_user.id,
            "Выберите дату выезда, затем нажмите на кнопку для продолжения.",
            reply_markup=button_to_continue(),
        )

        calendar_handler.show_calendar(
            message, min_date=date.today(), max_date=date.today() + timedelta(days=365)
        )

    else:
        bot.send_message(message.from_user.id, "Вы не выбрали дату заезда.")


@bot.message_handler(state=HotelsSearchStates.check_out_date)
def get_check_out_date(message: Message) -> None:
    """
    Обрабатывает ввод даты выезда и проверяет его корректность (корректность временного интервала).
    Переводит пользователя в состояние ввода количества гостей.
    :param message: Сообщение пользователя, содержащее дату выезда.
    :type message: Message
    :return: None
    """
    user_check_out_date = calendar_handler.selected_date

    if user_check_out_date:

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:

            if data["check_in_date"] < user_check_out_date:
                data["check_out_date"] = user_check_out_date

                bot.set_state(
                    message.from_user.id,
                    HotelsSearchStates.guests_number,
                    message.chat.id,
                )
                bot.send_message(
                    message.from_user.id,
                    "Введите количество гостей.",
                    reply_markup=ReplyKeyboardRemove(),
                )

            else:
                bot.send_message(
                    message.from_user.id,
                    "Дата выезда не может быть раньше или совпадать с датой заезда.",
                )
                calendar_handler.show_calendar(
                    message,
                    min_date=date.today(),
                    max_date=date.today() + timedelta(days=365),
                )

    else:
        bot.send_message(message.from_user.id, "Вы не выбрали дату выезда.")


@bot.message_handler(state=HotelsSearchStates.guests_number)
def get_guests_number(message: Message) -> None:
    """
    Обрабатывает ввод количества гостей и проверяет его корректность (валидность числового значения).
    Переводит пользователя в состояние ввода количества комнат.
    :param message: Сообщение пользователя, содержащее количество гостей.
    :type message: Message
    :return: None
    :raise ValueError: Если вводимое число не является целым положительным числом, не равным 0.
    """
    try:
        guests_number = int(message.text)

        if guests_number <= 0:
            raise ValueError

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["guests_number"] = guests_number

        bot.set_state(
            message.from_user.id, HotelsSearchStates.rooms_number, message.chat.id
        )
        bot.send_message(message.from_user.id, "Введите количество комнат.")

    except ValueError:
        bot.send_message(
            message.from_user.id,
            "Количество гостей может быть только целым положительным числом, не равным 0.",
        )


@bot.message_handler(state=HotelsSearchStates.rooms_number)
def get_rooms_number(message: Message) -> None:
    """
    Обрабатывает ввод количества комнат и проверяет его корректность (валидность числового значения).
    Переводит пользователя в состояние ввода минимальной стоимости.
    :param message: Сообщение пользователя, содержащее количество комнат.
    :type message: Message
    :return: None
    :raise ValueError: Если вводимое число не является целым положительным числом, не равным 0.
    """
    try:
        rooms_number = int(message.text)

        if rooms_number <= 0:
            raise ValueError

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["rooms_number"] = rooms_number

        bot.set_state(
            message.from_user.id, HotelsSearchStates.min_price, message.chat.id
        )
        bot.send_message(
            message.from_user.id,
            "Введите минимальную стоимость проживания в местной валюте.",
        )

    except ValueError:
        bot.send_message(
            message.from_user.id,
            "Количество комнат может быть только целым положительным числом, не равным 0.",
        )


@bot.message_handler(state=HotelsSearchStates.min_price)
def get_min_price(message: Message) -> None:
    """
    Обрабатывает ввод минимальной стоимости и проверяет его корректность (валидность числового значения).
    Переводит пользователя в состояние ввода максимальной стоимости.
    :param message: Сообщение пользователя, содержащее минимальную стоимость.
    :type message: Message
    :return: None
    :raise ValueError: Если вводимое число не является положительным числом или 0.
    """
    try:
        min_price = float(message.text)

        if min_price < 0:
            raise ValueError

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["min_price"] = min_price

        bot.set_state(
            message.from_user.id, HotelsSearchStates.max_price, message.chat.id
        )
        bot.send_message(
            message.from_user.id,
            "Введите максимальную стоимость проживания в местной валюте.",
        )

    except ValueError:
        bot.send_message(
            message.from_user.id,
            "Минимальная стоимость может быть только положительным числом или 0.",
        )


@bot.message_handler(state=HotelsSearchStates.max_price)
def get_max_price(message: Message) -> None:
    """
    Обрабатывает ввод максимальной стоимости и проверяет его корректность (валидность числового значения
    и корректность диапазона цен). Сбрасывает состояние пользователя.
    :param message: Сообщение пользователя, содержащее максимальную стоимость.
    :type message: Message
    :return: None
    :raise ValueError: Если вводимое число не является положительным числом, не равным 0.
    """
    try:
        max_price = float(message.text)

        if max_price <= 0:
            raise ValueError

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:

            if data["min_price"] < max_price:
                data["max_price"] = max_price

                text = (
                    f"1) Название города - {data["city_name"]}\n"
                    f"2) Дата заезда - {data["check_in_date"]}\n"
                    f"3) Дата выезда - {data["check_out_date"]}\n"
                    f"4) Количество гостей - {data["guests_number"]}\n"
                    f"5) Количество комнат - {data["rooms_number"]}\n"
                    f"6) Минимальная стоимость - {data["min_price"]}\n"
                    f"7) Максимальная стоимость - {data["max_price"]}"
                )

                bot.set_state(message.from_user.id, None, message.chat.id)
                bot.send_message(
                    message.from_user.id,
                    f"Введенная информация:\n{text}\n\n"
                    "Теперь выберите, какие отели нужно найти.",
                    reply_markup=inline_buttons.buttons_to_select_sorting_method(),
                )

            else:
                bot.send_message(
                    message.from_user.id,
                    "Максимальная стоимость проживания не может быть меньше или равной минимальной.",
                )

    except ValueError:
        bot.send_message(
            message.from_user.id,
            "Максимальная стоимость проживания может быть только положительным числом, не равным 0.",
        )
