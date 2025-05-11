from telebot.types import ReplyKeyboardMarkup, KeyboardButton


def button_to_continue() -> ReplyKeyboardMarkup:
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(KeyboardButton(text="Продолжить"))
    return keyboard


def buttons_to_select_event_weather_new_search_finish() -> ReplyKeyboardMarkup:
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    button1 = KeyboardButton(text="/input_information")
    button2 = KeyboardButton(text="/event_search")
    button3 = KeyboardButton(text="/weather_forecast")
    button4 = KeyboardButton(text="/finish")
    keyboard.add(button1)
    keyboard.add(button2, button3)
    keyboard.add(button4)
    return keyboard
