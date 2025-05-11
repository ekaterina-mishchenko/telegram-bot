from telebot.handler_backends import State, StatesGroup


class SearchStates(StatesGroup):
    city = State()
    check_in_date = State()
    check_out_date = State()
    guests_number = State()
    rooms_number = State()
    min_price = State()
    max_price = State()
    city_name = State()
    days = State()
