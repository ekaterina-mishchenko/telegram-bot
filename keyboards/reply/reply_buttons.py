from telebot.types import ReplyKeyboardMarkup, KeyboardButton


def button_to_continue() -> ReplyKeyboardMarkup:
    """
    Создаёт клавиатуру с кнопкой "Продолжить".
    :return: Объект клавиатуры с кнопкой.
    :rtype: ReplyKeyboardMarkup
    """
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(KeyboardButton(text="Продолжить"))
    return keyboard


def button_to_start() -> ReplyKeyboardMarkup:
    """
    Создаёт клавиатуру с кнопкой "/start".
    :return: Объект клавиатуры с кнопкой.
    :rtype: ReplyKeyboardMarkup
    """
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(KeyboardButton(text="/start"))
    return keyboard


def reply_buttons_to_select_next_step() -> ReplyKeyboardMarkup:
    """
    Создаёт клавиатуру с кнопками:
    - "/input_information" (ввод информации для поиска отелей)
    - "/event_search" (поиск развлекательных мероприятий)
    - "/weather_forecast" (запрос прогноза погоды)
    - "/history" (вывод истории запросов и поиска отелей)
    - "/help" (вывод списка доступных командах бота)
    - "/finish" (завершение диалога с ботом)
    :return: Объект клавиатуры с кнопками.
    :rtype: ReplyKeyboardMarkup
    """
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    button1 = KeyboardButton(text="/input_information")
    button2 = KeyboardButton(text="/event_search")
    button3 = KeyboardButton(text="/weather_forecast")
    button4 = KeyboardButton(text="/history")
    button5 = KeyboardButton(text="/help")
    button6 = KeyboardButton(text="/finish")
    keyboard.add(button1)
    keyboard.add(button2, button3)
    keyboard.add(button4, button5, button6)
    return keyboard
