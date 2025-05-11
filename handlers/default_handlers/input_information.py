from telebot.types import Message, CallbackQuery, ReplyKeyboardRemove

from keyboards.inline import calendar_handler, inline_buttons

from keyboards.reply.reply_buttons import button_to_continue
from states.user_states import SearchStates
from loader import bot


@bot.message_handler(commands=["input_information"])
def bot_input_info(message: Message) -> None:

    bot.set_state(message.from_user.id, SearchStates.city, message.chat.id)
    bot.send_message(
        message.from_user.id, f"{message.from_user.full_name}, введите название города:"
    )


@bot.callback_query_handler(
    func=lambda callback_query: callback_query.data == "/input_information"
)
def handle_input_info_callback(callback_query: CallbackQuery) -> None:
    bot.set_state(
        callback_query.from_user.id,
        SearchStates.city,
        callback_query.message.chat.id,
    )
    bot.send_message(
        callback_query.from_user.id,
        f"{callback_query.from_user.full_name}, введите название города:",
    )


@bot.message_handler(state=SearchStates.city)
def get_city(message: Message) -> None:
    if message.text.isalpha():

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["city"] = message.text

        bot.set_state(message.from_user.id, SearchStates.check_in_date, message.chat.id)
        bot.send_message(
            message.from_user.id,
            "Выберите дату заезда, затем нажмите на кнопку для продолжения",
            reply_markup=button_to_continue(),
        )

        calendar_handler.show_calendar(message)

    else:
        bot.send_message(
            message.from_user.id, "Название города не может содержать цифры."
        )


@bot.message_handler(state=SearchStates.check_in_date)
def get_check_in_date(message: Message) -> None:

    user_check_in_date = calendar_handler.selected_date

    if user_check_in_date:

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["check_in_date"] = user_check_in_date

        bot.set_state(
            message.from_user.id, SearchStates.check_out_date, message.chat.id
        )
        bot.send_message(
            message.from_user.id,
            "Выберите дату выезда, затем нажмите на кнопку для продолжения",
            reply_markup=button_to_continue(),
        )

        calendar_handler.show_calendar(message)

    else:
        bot.send_message(message.from_user.id, "Вы не выбрали дату заезда.")


@bot.message_handler(state=SearchStates.check_out_date)
def get_check_out_date(message: Message) -> None:

    user_check_out_date = calendar_handler.selected_date

    if user_check_out_date:

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:

            if data["check_in_date"] < user_check_out_date:
                data["check_out_date"] = user_check_out_date

                bot.set_state(
                    message.from_user.id, SearchStates.guests_number, message.chat.id
                )
                bot.send_message(
                    message.from_user.id,
                    "Введите количество гостей",
                    reply_markup=ReplyKeyboardRemove(),
                )

            else:
                bot.send_message(
                    message.from_user.id,
                    "Дата выезда не может быть раньше или совпадать с датой заезда",
                )
                calendar_handler.show_calendar(message)

    else:
        bot.send_message(message.from_user.id, "Вы не выбрали дату выезда.")


@bot.message_handler(state=SearchStates.guests_number)
def get_guests_number(message: Message) -> None:

    try:
        guests_number = int(message.text)

        if guests_number <= 0:
            raise ValueError

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["guests_number"] = guests_number

        bot.set_state(message.from_user.id, SearchStates.rooms_number, message.chat.id)
        bot.send_message(message.from_user.id, "Введите количество комнат")

    except ValueError:
        bot.send_message(
            message.from_user.id,
            "Количество гостей может быть только целым положительным числом, не равным 0.",
        )


@bot.message_handler(state=SearchStates.rooms_number)
def get_rooms_number(message: Message) -> None:

    try:
        rooms_number = int(message.text)

        if rooms_number <= 0:
            raise ValueError

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["rooms_number"] = rooms_number

        bot.set_state(message.from_user.id, SearchStates.min_price, message.chat.id)
        bot.send_message(message.from_user.id, "Введите минимальную стоимость")

    except ValueError:
        bot.send_message(
            message.from_user.id,
            "Количество комнат может быть только целым положительным числом, не равным 0.",
        )


@bot.message_handler(state=SearchStates.min_price)
def get_min_price(message: Message) -> None:

    try:
        min_price = float(message.text)

        if min_price <= 0:
            raise ValueError

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            data["min_price"] = min_price

        bot.set_state(message.from_user.id, SearchStates.max_price, message.chat.id)
        bot.send_message(message.from_user.id, "Введите максимальную стоимость")

    except ValueError:
        bot.send_message(
            message.from_user.id,
            "Минимальная стоимость может быть только положительным числом, не равным 0.",
        )


@bot.message_handler(state=SearchStates.max_price)
def get_max_price(message: Message) -> None:

    try:
        max_price = float(message.text)

        if max_price <= 0:
            raise ValueError

        with bot.retrieve_data(message.from_user.id, message.chat.id) as data:

            if data["min_price"] < max_price:
                data["max_price"] = max_price

                text = (
                    f"1) Город - {data["city"]}\n"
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
                    f"Теперь выберите, какие отели нужно найти:",
                    reply_markup=inline_buttons.buttons_to_select_sorting_method(),
                )

            else:
                bot.send_message(
                    message.from_user.id,
                    "Максимальная стоимость не может быть меньше или равной минимальной",
                )

    except ValueError:
        bot.send_message(
            message.from_user.id,
            "Максимальная стоимость может быть только положительным числом, не равным 0.",
        )
