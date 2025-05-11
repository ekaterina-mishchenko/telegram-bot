from datetime import date

from telegram_bot_calendar import DetailedTelegramCalendar, LSTEP

from loader import bot


selected_date = None


def show_calendar(message) -> None:
    global selected_date
    calendar, step = DetailedTelegramCalendar(
        min_date=date.today(), locale="ru"
    ).build()
    bot.send_message(message.chat.id, f"{LSTEP[step]}", reply_markup=calendar)


@bot.callback_query_handler(func=DetailedTelegramCalendar.func())
def calendar_callback(call):

    global selected_date
    result, key, step = DetailedTelegramCalendar(
        min_date=date.today(), locale="ru"
    ).process(call.data)
    if not result and key:
        bot.edit_message_text(
            f"{LSTEP[step]}",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=key,
        )
    elif result:
        bot.edit_message_text(
            f"{result}", call.message.chat.id, call.message.message_id
        )
        selected_date = result
