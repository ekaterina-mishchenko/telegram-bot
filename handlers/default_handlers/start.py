from telebot.types import Message, ReplyKeyboardRemove
from peewee import IntegrityError

from loader import bot
from database.models import UserDB
from keyboards.inline.inline_buttons import (
    inline_buttons_to_select_next_step,
)


@bot.message_handler(commands=["start"])
def bot_start(message: Message) -> None:
    """
    Хэндлер для команды "/start" для начала диалога с ботом.
    Сбрасывает состояние пользователя, пытается зарегистрировать нового пользователя в базе данных.
    Если пользователь уже существует (возникает IntegrityError), приветствует его как постоянного пользователя.
    В обоих случаях отправляет приветственное сообщение с клавиатурой для выбора дальнейшего действия.
    :param message: Сообщение пользователя, содержащее команду.
    :type message: Message
    :return: None
    :raise IntegrityError: Если пользователь уже был зарегистрирован и добавлен в базу данных.
    """
    bot.delete_state(message.from_user.id, message.chat.id)

    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    last_name = message.from_user.last_name

    try:
        UserDB.create(
            user_id=user_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
        )

        bot.reply_to(
            message,
            f"Привет, {first_name}!\nЯ бот по поиску отелей.",
            reply_markup=ReplyKeyboardRemove(),
        )

        bot.send_message(
            user_id,
            "Для поиска отелей мне будет нужна информация. Начните новый поиск (/input_information)."
            "\nНайденные отели будут добавлены в историю запросов и доступны для просмотра (/history)."
            "\n\nВы также можете посмотреть прогноз погоды (/weather_forecast) "
            "или найти развлекательные мероприятия, которые помогут сделать Вашу поездку незабываемой (/event_search)."
            "\n\nЧтобы узнать о всех моих возможностях введите команду /help.",
            reply_markup=inline_buttons_to_select_next_step(),
        )

    except IntegrityError:
        bot.reply_to(
            message,
            f"{first_name}, рад вас снова видеть!",
            reply_markup=ReplyKeyboardRemove(),
        )

        bot.send_message(
            user_id,
            "Для начала нового поиска введите команду /input_information,"
            "\nдля просмотра прогноза погоды - /weather_forecast,"
            "\nдля поиска развлекательных мероприятий - /event_search,"
            "\nдля просмотра истории запросов - /history,"
            "\nчтобы узнать о всех моих возможностях - /help.",
            reply_markup=inline_buttons_to_select_next_step(),
        )
