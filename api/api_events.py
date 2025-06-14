"""
Модуль для работы с внешним API по поиску развлекательных мероприятий (Booking.com через RapidAPI).

Функционал:
- Получение идентификатора города по его названию через API Booking.com (RapidAPI)
- Поиск развлекательных мероприятий по названию города и заданному диапазону дат
- Формирование объектов Event с данными по каждому найденному развлекательному мероприятию
- Обработка ошибок и возврат информативных сообщений

Классы:
- DataError: Исключение для ошибок данных, полученных от API сайта
- Event: Класс для хранения и форматирования информации о развлекательном мероприятии

Функции:
- api_events_request: Выполняет универсальный запрос к API Booking.com
- search_location: Получает уникальный идентификатор города по его названию
- api_events_search_request: Осуществляет поиск развлекательных мероприятий по параметрам

Требует переменные окружения:
- RAPID_API_KEY — ключ доступа к RapidAPI
- RAPID_API_HOST_BOOKING_COM — адрес API Booking.com
"""

import requests
from typing import Any, Dict, List, Union

from requests import HTTPError

from config_data.config import RAPID_API_KEY, RAPID_API_HOST_BOOKING_COM


class DataError(Exception):
    """
    Дочерний класс DataError - исключение, возникающее при ошибках обработки данных, полученных от API сайта.
    """

    pass


class Event:
    """
    Базовый класс для хранения и форматирования информации о развлекательном мероприятии.

    Args:
        event_name (str): Название развлекательного мероприятия
        event_description (str): Краткое описание развлекательного мероприятия
        price_amount (float): Цена
        price_currency (str): Валюта
        small_photo (str): Фото мероприятия
    """

    def __init__(
        self,
        event_name: str,
        event_description: str,
        price_amount: float,
        price_currency: str,
        small_photo: str,
    ) -> None:
        """
        Инициализирует переменные, содержащие информацию о развлекательном мероприятии.
        :param event_name: Название развлекательного мероприятия
        :type event_name: str
        :param event_description: Краткое описание развлекательного мероприятия
        :type event_description: str
        :param price_amount: Цена
        :type price_amount: float
        :param price_currency: Валюта
        :type price_currency: str
        :param small_photo: Фото мероприятия
        :type small_photo: str
        :return: None
        """
        self.event_name = event_name
        self.event_description = event_description
        self.price_amount = price_amount
        self.price_currency = price_currency
        self.small_photo = small_photo

    def __str__(self) -> str:
        """
        Выводит информацию о развлекательном мероприятии.
        :return: Информация о развлекательном мероприятии.
        :rtype: str
        """
        return (
            f"*{self.event_name}*\n"
            f"Описание: {self.event_description}\n"
            f"Цена: {self.price_amount} {self.price_currency}"
        )


def api_events_request(
    method_name: str, querystring: Dict[str, Any]
) -> Union[Dict[str, Any], str]:
    """
    Выполняет универсальный запрос к API Booking.com.
    :param method_name: Название метода.
    :type method_name: str
    :param querystring: Параметры запроса.
    :type querystring: Dict[str, Any]
    :return: Ответ от API (Dict[str, Any]) / описание ошибки (str).
    :rtype: Union[Dict[str, Any], str]
    :raise HTTPError: При возникновении ошибки во время получения ответа от API сайта.
    :raise Exception: При возникновении любой другой ошибки.
    """
    url = f"https://{RAPID_API_HOST_BOOKING_COM}/api/v1/attraction/{method_name}"
    headers = {
        "x-rapidapi-key": RAPID_API_KEY,
        "x-rapidapi-host": RAPID_API_HOST_BOOKING_COM,
    }

    try:
        response = requests.get(url, headers=headers, params=querystring)
        return response.json()

    except HTTPError as error:
        return f"Ошибка от API: {error}."

    except Exception as exc:
        return f"Непредвиденная ошибка: {exc}."


def search_location(city_name: str) -> Union[str, int]:
    """
    Получает идентификатор города по его названию.
    :param city_name: Название города.
    :type city_name: str
    :return: Идентификатор города (int) / описание ошибки (str).
    :rtype: Union[str, int]
    :raise DataError: Если город не найден.
    """
    querystring = {"query": city_name, "languagecode": "ru"}
    response_result = api_events_request(
        method_name="searchLocation", querystring=querystring
    )

    try:
        if not isinstance(response_result, dict):
            raise DataError

        response_data = response_result.get("data", {})

        if not response_data:
            raise DataError

        response_destinations = response_data.get("destinations", {})

        if not response_destinations:
            raise DataError

        for i_destination in response_destinations:

            if i_destination.get("cityName") == city_name:
                return i_destination.get("id")

        else:
            raise DataError

    except DataError:
        return "Город не найден."


def api_events_search_request(
    city_name: str,
    start_date: str,
    end_date: str,
) -> Union[List[Event], str]:
    """
    Осуществляет поиск развлекательных мероприятий по параметрам.
    :param city_name: Название города.
    :type city_name: str
    :param start_date: Начальная дата поиска.
    :type start_date: str
    :param end_date: Конечная дата поиска.
    :type end_date: str
    :return: Список объектов класса Event (List[Event]) / описание ошибки (str).
    :rtype: Union[List[Event], str]
    :raise DataError: При неудачном запросе к API сайта Booking.com.
    """
    destination_id = search_location(city_name)
    if destination_id == "Город не найден.":
        return destination_id

    querystring = {
        "id": destination_id,
        "startDate": start_date,
        "endDate": end_date,
        "sortBy": "trending",
        "page": "1",
        "languagecode": "ru",
    }

    try:
        response_result = api_events_request(
            method_name="searchAttractions", querystring=querystring
        )

        if not isinstance(response_result, dict):
            raise DataError

        response_data = response_result.get("data")

        if not isinstance(response_data, dict):
            raise DataError

        response_products = response_data.get("products")

        if not isinstance(response_products, list):
            raise DataError

        returned_result = []

        for i_product in response_products:

            if not isinstance(i_product, dict):
                raise DataError

            event_name = i_product.get("name")
            event_description = i_product.get("shortDescription")
            event_photo = i_product.get("primaryPhoto")

            if not isinstance(event_photo, dict):
                raise DataError

            small_photo = event_photo.get("small")

            event_price = i_product.get("representativePrice")

            if not isinstance(event_price, dict):
                raise DataError

            price_amount = event_price.get("chargeAmount")
            price_currency = event_price.get("currency")

            returned_result.append(
                Event(
                    event_name,
                    event_description,
                    price_amount,
                    price_currency,
                    small_photo,
                )
            )

        return returned_result

    except DataError:
        return "Неудачный запрос к API сайта Booking.com."
