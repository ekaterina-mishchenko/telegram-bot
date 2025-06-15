from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton


def button_for_input_info() -> InlineKeyboardMarkup:
    """
    Создаёт клавиатуру с кнопкой "input_information" (ввод информации для поиска отелей).
    :return: Объект клавиатуры с кнопкой.
    :rtype: InlineKeyboardMarkup
    """
    keyboard = InlineKeyboardMarkup()
    keyboard.add(
        InlineKeyboardButton(
            text="input_information", callback_data="/input_information"
        )
    )
    return keyboard


def button_for_weather() -> InlineKeyboardMarkup:
    """
    Создаёт клавиатуру с кнопкой "weather_forecast" (запрос прогноза погоды).
    :return: Объект клавиатуры с кнопкой.
    :rtype: InlineKeyboardMarkup
    """
    keyboard = InlineKeyboardMarkup()
    keyboard.add(
        InlineKeyboardButton(text="weather_forecast", callback_data="/weather_forecast")
    )
    return keyboard


def button_for_event_search() -> InlineKeyboardMarkup:
    """
    Создаёт клавиатуру с кнопкой "event_search" (поиск развлекательных мероприятий).
    :return: Объект клавиатуры с кнопкой.
    :rtype: InlineKeyboardMarkup
    """
    keyboard = InlineKeyboardMarkup()
    keyboard.add(
        InlineKeyboardButton(text="event_search", callback_data="/event_search")
    )
    return keyboard


def button_for_history() -> InlineKeyboardMarkup:
    """
    Создаёт клавиатуру с кнопкой "history" (вывод истории запросов и поиска отелей)
    :return: Объект клавиатуры с кнопками.
    :rtype: InlineKeyboardMarkup
    """
    keyboard = InlineKeyboardMarkup()
    keyboard.add(InlineKeyboardButton(text="history", callback_data="/history"))
    return keyboard


def buttons_to_select_sorting_method() -> InlineKeyboardMarkup:
    """
    Создаёт клавиатуру с кнопками:
    - "Cамые доступные отели" (/low_price)
    - "Cамые популярные отели" (/guest_rating)
    - "Отели, находящиеся ближе всего к центру" (/best_deal)
    :return: Объект клавиатуры с кнопками.
    :rtype: InlineKeyboardMarkup
    """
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


def inline_buttons_to_select_next_step() -> InlineKeyboardMarkup:
    """
    Создаёт клавиатуру с кнопками:
    - "input_information" (ввод информации для поиска отелей)
    - "event_search" (поиск развлекательных мероприятий)
    - "weather_forecast" (запрос прогноза погоды)
    - "history" (вывод истории запросов и поиска отелей)
    - "help" (вывод списка доступных командах бота)
    - "finish" (завершение диалога с ботом)
    :return: Объект клавиатуры с кнопками.
    :rtype: InlineKeyboardMarkup
    """
    keyboard = InlineKeyboardMarkup()
    button1 = InlineKeyboardButton(
        text="input_information", callback_data="/input_information"
    )
    button2 = InlineKeyboardButton(text="event_search", callback_data="/event_search")
    button3 = InlineKeyboardButton(
        text="weather_forecast", callback_data="/weather_forecast"
    )
    button4 = InlineKeyboardButton(text="history", callback_data="/history")
    button5 = InlineKeyboardButton(text="help", callback_data="/help")
    button6 = InlineKeyboardButton(text="finish", callback_data="/finish")
    keyboard.add(button1)
    keyboard.add(button2, button3)
    keyboard.add(button4, button5, button6)
    return keyboard
