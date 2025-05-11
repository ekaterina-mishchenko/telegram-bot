from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton


def button_for_input_info() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup()
    keyboard.add(
        InlineKeyboardButton(
            text="input_information", callback_data="/input_information"
        )
    )
    return keyboard


def button_for_weather() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup()
    keyboard.add(
        InlineKeyboardButton(text="weather_forecast", callback_data="/weather_forecast")
    )
    return keyboard


def button_for_input_info_or_finish() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup()
    button1 = InlineKeyboardButton(
        text="input_information", callback_data="/input_information"
    )
    button2 = InlineKeyboardButton(text="finish", callback_data="/finish")
    keyboard.add(button1)
    keyboard.add(button2)
    return keyboard


def buttons_to_select_sorting_method() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup()
    button1 = InlineKeyboardButton(
        text="Cамые доступные отели", callback_data="/low_price"
    )
    button2 = InlineKeyboardButton(
        text="Cамые популярные отели", callback_data="/guest_rating"
    )
    button3 = InlineKeyboardButton(
        text="Отели, находящиеся ближе всего к центру", callback_data="/best_deal"
    )
    keyboard.add(button1)
    keyboard.add(button2)
    keyboard.add(button3)
    return keyboard


def buttons_to_select_event_weather_new_search_finish() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup()
    button1 = InlineKeyboardButton(
        text="input_information", callback_data="/input_information"
    )
    button2 = InlineKeyboardButton(text="event_search", callback_data="/event_search")
    button3 = InlineKeyboardButton(
        text="weather_forecast", callback_data="/weather_forecast"
    )
    button4 = InlineKeyboardButton(text="finish", callback_data="/finish")
    keyboard.add(button1)
    keyboard.add(button2, button3)
    keyboard.add(button4)
    return keyboard
