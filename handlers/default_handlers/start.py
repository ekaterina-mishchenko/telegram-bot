from telebot.types import Message

from loader import bot

from keyboards.inline.inline_buttons import (
    buttons_to_select_event_weather_new_search_finish,
)


@bot.message_handler(commands=["start"])
def bot_start(message: Message):
    bot.delete_state(message.from_user.id, message.chat.id)
    bot.reply_to(
        message,
        f"Привет, {message.from_user.full_name}!"
        "\nЯ бот по поиску отелей."
        "\n\nДля поиска отелей мне будет нужна информация. Начните новый поиск (/input_information)."
        "\n\nВы также можете посмотреть прогноз погоды (/weather_forecast) "
        "или найти мероприятия, которые помогут сделать Вашу поездку незабываемой (/event_search)."
        "\n\nЧтобы узнать о всех моих возможностях введите команду /help.",
        reply_markup=buttons_to_select_event_weather_new_search_finish(),
    )
