from telebot.handler_backends import State, StatesGroup


class HotelsSearchStates(StatesGroup):
    """
    Дочерний класс, содержащий состояния, необходимые для поэтапного сбора информации от пользователя.
    Состояние для ввода данных, относящихся к поиску отелей:
    - city_name (название города)
    - check_in_date (дата заезда)
    - check_out_date (дата выезда)
    - guests_number (количество гостей)
    - rooms_number (количество комнат)
    - min_price (минимальная стоимость)
    - max_price (максимальная стоимость)
    """

    city_name = State()
    check_in_date = State()
    check_out_date = State()
    guests_number = State()
    rooms_number = State()
    min_price = State()
    max_price = State()


class WeatherStates(StatesGroup):
    """
    Дочерний класс, содержащий состояния, необходимые для поэтапного сбора информации от пользователя.
    Состояние для ввода данных, относящихся к прогнозу погоды:
    - city_name (название города)
    - days (количество дней)
    """

    city_name = State()
    days = State()


class EventsSearchStates(StatesGroup):
    """
    Дочерний класс, содержащий состояния, необходимые для поэтапного сбора информации от пользователя.
    Состояние для ввода данных, относящихся к поиску развлекательных мероприятий:
    - city_name (название города)
    - start_date (начальная дата периода поиска)
    - end_date (конечная дата периода поиска)
    """

    city_name = State()
    start_date = State()
    end_date = State()


class HistoryStates(StatesGroup):
    """
    Дочерний класс, содержащий состояния, необходимые для поэтапного сбора информации от пользователя.
    Состояние для ввода данных, относящихся к выводу истории запросов:
    - search_date (дата, за которую выводить историю запросов)
    """

    search_date = State()
