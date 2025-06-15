from datetime import date
from typing import Optional

from peewee import (
    SqliteDatabase,
    Model,
    DateField,
    TextField,
    IntegerField,
    CharField,
    FloatField,
    ForeignKeyField,
)


bot_database = SqliteDatabase("telegram_bot.db")


class BaseModel(Model):
    """
    Базовая модель с полем даты создания записи.

    Args:
        created_at (date): Дата создания записи, по умолчанию текущая дата
    """

    created_at: date = DateField(default=date.today)

    class Meta:
        database = bot_database


class UserDB(BaseModel):
    """
    Модель пользователя.

    Args:
        user_id (int): Уникальный идентификатор пользователя (primary key)
        username (Optional[str]): Имя пользователя в Telegram (может отсутствовать)
        first_name (str): Имя пользователя
        last_name (Optional[str]): Фамилия пользователя (может отсутствовать)
    """

    user_id = IntegerField(primary_key=True)
    username = CharField(null=True)
    first_name = CharField()
    last_name = CharField(null=True)


class HotelDB(BaseModel):
    """
    Модель отеля.

    Args:
        search_type (str): Критерий сортировки
        hotel_name (str): Название отеля
        hotel_url (str): Ссылка на бронирование
        hotel_description (str): Описание отеля
        hotel_price (float): Цена за проживание
        price_currency (str): Валюта
        hotel_latitude (float): Географическая широта отеля
        hotel_longitude (float): Географическая долгота отеля
        hotel_photo (str): Фотографии отеля
        user (UserDB): Внешний ключ на пользователя, которому был выдан отель в качестве результата поиска
    """

    search_type = CharField()
    hotel_name = CharField()
    hotel_url = CharField()
    hotel_description = TextField()
    hotel_price = FloatField()
    price_currency = CharField()
    hotel_latitude = FloatField()
    hotel_longitude = FloatField()
    hotel_photo = CharField()
    user = ForeignKeyField(UserDB, backref="hotels")

    def __str__(self) -> str:
        """
        Выводит информацию об отеле.
        :return: Информация об отеле.
        :rtype: str
        """
        return (
            f"*{self.hotel_name}*\n\n"
            f"Дата добавления: {self.created_at}\n"
            f"Критерий сортировки: {self.search_type}\n\n"
            f"Ссылка на бронирование: {self.hotel_url}\n"
            f"Описание: {self.hotel_description}\n"
            f"Цена: {self.hotel_price} {self.price_currency}\n"
            f"Координаты: {self.hotel_latitude}, {self.hotel_longitude}"
        )


def create_models() -> None:
    """
    Создаёт таблицы в базе данных для моделей UserDB и HotelDB.
    Если таблицы уже существуют, они не будут перезаписаны.
    :return: None
    """
    bot_database.create_tables([UserDB, HotelDB])
