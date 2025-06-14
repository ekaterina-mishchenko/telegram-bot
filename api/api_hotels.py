"""
Модуль для работы с внешним API по поиску отелей (Booking.com через RapidAPI).

Функционал:
- Поиск города и получение его dest_id
- Поиск отелей с фильтрацией (по цене, расстоянию от центра города, отзывам пользователей)
- Получение информации об отеле
- Формирование объектов Hotel с данными по каждому найденному отелю
- Добавление информации о каждом найденном отеле в базу данных
- Обработка ошибок и возврат информативных сообщений

Классы:
- DataError: Исключение для ошибок данных, полученных от API сайта
- Hotel: Класс для хранения и форматирования информации об отеле

Функции:
- api_hotels_request: Выполняет универсальный запрос к API Booking.com
- search_destination: Получает dest_id города по его названию
- get_hotel_photos: Получает список URL фотографий отеля
- get_hotel_details: Получает ссылку на бронирование
- search_hotels: Осуществляет поиск отелей по параметрам
- distance_from_city_centre: Получает список отелей, отсортированных по удалённости от центра города
- best_reviewed_first: Получает список отелей, отсортированных по отзывам пользователей
- price_lowest_first: Получает список отелей, отсортированных по цене за проживание
- result_handler: Формирует список объектов Hotel из ответа API

Требует переменные окружения:
- RAPID_API_KEY — ключ доступа к RapidAPI
- RAPID_API_HOST_BOOKING_COM — адрес API Booking.com
"""

import requests
from typing import Any, Dict, List, Union

from peewee import IntegrityError
from requests import HTTPError

from database.models import HotelDB
from config_data.config import RAPID_API_KEY, RAPID_API_HOST_BOOKING_COM


class DataError(Exception):
    """
    Дочерний класс DataError - исключение, возникающее при ошибках обработки данных, полученных от API сайта.
    """

    pass


class Hotel:
    """
    Базовый класс для хранения и форматирования информации об отеле.

    Args:
        hotel_name (str): Название отеля
        hotel_url (str): Ссылка на бронирование
        accessibility_label (str): Описание отеля
        price (float): Цена за проживание
        currency (str): Валюта
        check_in_date (str): Дата заезда
        check_out_date (str): Дата выезда
        photo_urls (List[str]): Список URL фотографий отеля
        latitude (float): Географическая широта отеля
        longitude (float): Географическая долгота отеля
    """

    def __init__(
        self,
        hotel_name: str,
        hotel_url: str,
        accessibility_label: str,
        price: float,
        currency: str,
        check_in_date: str,
        check_out_date: str,
        photo_urls: List[str],
        latitude: float,
        longitude: float,
    ) -> None:
        """
        Инициализирует переменные, содержащие информацию об отеле.
        :param hotel_name: Название отеля
        :type hotel_name: str
        :param hotel_url: Ссылка на бронирование
        :type hotel_url: str
        :param accessibility_label: Описание отеля
        :type accessibility_label: str
        :param price: Цена за проживание
        :type price: float
        :param currency: Валюта
        :type currency: str
        :param check_in_date: Дата заезда
        :type check_in_date: str
        :param check_out_date: Дата выезда
        :type check_out_date: str
        :param photo_urls: Список URL фотографий отеля
        :type photo_urls: List[str]
        :param latitude: Географическая широта отеля
        :type latitude: float
        :param longitude: Географическая долгота отеля
        :type longitude: float
        :return: None
        """
        self.hotel_name = hotel_name
        self.hotel_url = hotel_url
        self.accessibility_label = accessibility_label
        self.price = round(price, 2)
        self.currency = currency
        self.check_in_date = check_in_date
        self.check_out_date = check_out_date
        self.photo_urls = photo_urls
        self.latitude = round(latitude, 5)
        self.longitude = round(longitude, 5)

    def __str__(self) -> str:
        """
        Выводит информацию об отеле.
        :return: Информация об отеле.
        :rtype: str
        """
        return (
            f"*{self.hotel_name}*\n"
            f"Ссылка на бронирование: {self.hotel_url}\n"
            f"Описание: {self.accessibility_label}\n\n"
            f"Цена за проживание: {self.price} {self.currency}\n\n"
            f"Дата заезда: {self.check_in_date}\n"
            f"Дата выезда: {self.check_out_date}\n\n"
            f"Географические координаты: {self.latitude}, {self.longitude}\n"
        )


def api_hotels_request(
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
    url = f"https://{RAPID_API_HOST_BOOKING_COM}/api/v1/hotels/{method_name}"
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


def search_destination(city_name: str) -> Union[str, int]:
    """
    Получает dest_id города по его названию.
    :param city_name: Название города.
    :type city_name: str
    :return: dest_id города (int) / описание ошибки (str).
    :rtype: Union[str, int]
    :raise DataError: Если город не найден.
    """
    querystring = {"query": city_name}
    response_result = api_hotels_request(
        method_name="searchDestination", querystring=querystring
    )

    try:
        if not isinstance(response_result, dict):
            raise DataError

        response_data = response_result.get("data", {})

        if not response_data:
            raise DataError

        for i_destination in response_data:

            if i_destination.get("search_type") == "city":
                return i_destination.get("dest_id")

        else:
            raise DataError

    except DataError:
        return "Город не найден."


def get_hotel_photos(hotel_id: int) -> Union[List[str], str]:
    """
    Получает список URL фотографий отеля.
    :param hotel_id: Идентификатор отеля.
    :type hotel_id: int
    :return: Список URL фотографий отеля (List[str]) / описание ошибки (str).
    :rtype: Union[List[str], str]
    :raise DataError: Если фотографии отеля не найдены.
    """
    querystring = {"hotel_id": hotel_id}
    response_result = api_hotels_request(
        method_name="getHotelPhotos", querystring=querystring
    )

    try:
        if not isinstance(response_result, dict):
            raise DataError

        response_data = response_result.get("data", [])

        if not response_data:
            raise DataError

        photos_urls = [i_url.get("url") for i_url in response_data]
        return photos_urls

    except DataError:
        return "Фотографии отеля не найдены."


def get_hotel_details(hotel_id: int, check_in_date: str, check_out_date: str) -> str:
    """
    Получает ссылку на бронирование.
    :param hotel_id: Идентификатор отеля.
    :type hotel_id: int
    :param check_in_date: Дата заезда.
    :type check_in_date: str
    :param check_out_date: Дата выезда.
    :type check_out_date: str
    :return: Ссылка на бронирование (str) / описание ошибки (str).
    :rtype: str
    :raise DataError: Если отсутствует ссылка на бронирование.
    """
    querystring = {
        "hotel_id": hotel_id,
        "arrival_date": check_in_date,
        "departure_date": check_out_date,
    }
    response_result = api_hotels_request(
        method_name="getHotelDetails", querystring=querystring
    )

    try:
        if not isinstance(response_result, dict):
            raise DataError

        response_data = response_result.get("data", {})

        if not response_data:
            raise DataError

        hotel_url = response_data.get("url")
        return hotel_url

    except DataError:
        return "Отсутствует ссылка на бронирование."


def search_hotels(
    city_name: str,
    arrival_date: str,
    departure_date: str,
    number_of_guests: int,
    number_of_rooms: int,
    min_price: float,
    max_price: float,
    sort_by: str,
) -> Union[Dict[str, Any], str]:
    """
    Осуществляет поиск отелей по параметрам.
    :param city_name: Название города.
    :type city_name: str
    :param arrival_date: Дата заезда.
    :type arrival_date: str
    :param departure_date: Дата выезда.
    :type departure_date: str
    :param number_of_guests: Количество гостей.
    :type number_of_guests: int
    :param number_of_rooms: Количество комнат.
    :type number_of_rooms: int
    :param min_price: Минимальная стоимость.
    :type min_price: float
    :param max_price: Максимальная стоимость.
    :type max_price: float
    :param sort_by: Критерий сортировки.
    :type sort_by: str
    :return: Ответ API (Dict[str, Any]) / описание ошибки (str).
    :rtype: Union[Dict[str, Any], str]
    :raise DataError: При неудачном запросе к API сайта Booking.com.
    """
    dest_id = search_destination(city_name)
    if dest_id == "Город не найден.":
        return "Город не найден"

    querystring = {
        "dest_id": dest_id,
        "search_type": "CITY",
        "arrival_date": arrival_date,
        "departure_date": departure_date,
        "adults": number_of_guests,
        "room_qty": number_of_rooms,
        "page_number": "1",
        "price_min": min_price,
        "price_max": max_price,
        "sort_by": sort_by,
        "units": "metric",
        "temperature_unit": "c",
        "languagecode": "ru",
    }

    response_result = api_hotels_request(
        method_name="searchHotels", querystring=querystring
    )

    try:
        if not isinstance(response_result, dict):
            raise DataError

        return response_result

    except DataError:
        return "Неудачный запрос к API сайта Booking.com."


def distance_from_city_centre(
    city_name: str,
    arrival_date: str,
    departure_date: str,
    number_of_guests: int,
    number_of_rooms: int,
    min_price: float,
    max_price: float,
    user_id: int,
) -> Union[List[Hotel], str]:
    """
    Получает список отелей, отсортированных по удалённости от центра города.
    :param city_name: Название города.
    :type city_name: str
    :param arrival_date: Дата заезда.
    :type arrival_date: str
    :param departure_date: Дата выезда.
    :type departure_date: str
    :param number_of_guests: Количество гостей.
    :type number_of_guests: int
    :param number_of_rooms: Количество комнат.
    :type number_of_rooms: int
    :param min_price: Минимальная стоимость.
    :type min_price: float
    :param max_price: Максимальная стоимость.
    :type max_price: float
    :param user_id: Идентификатор пользователя
    :type user_id: int
    :return: Список отелей, отсортированных по удалённости от центра города (List[Hotel]) / описание ошибки (str).
    :rtype: Union[List[Hotel], str]
    """
    sort_by = "distance"
    response_result = search_hotels(
        city_name,
        arrival_date,
        departure_date,
        number_of_guests,
        number_of_rooms,
        min_price,
        max_price,
        sort_by=sort_by,
    )

    return result_handler(response_result, user_id, sort_by)


def best_reviewed_first(
    city_name: str,
    arrival_date: str,
    departure_date: str,
    number_of_guests: int,
    number_of_rooms: int,
    min_price: float,
    max_price: float,
    user_id: int,
) -> Union[List[Hotel], str]:
    """
    Получает список отелей, отсортированных по отзывам пользователей.
    :param city_name: Название города.
    :type city_name: str
    :param arrival_date: Дата заезда.
    :type arrival_date: str
    :param departure_date: Дата выезда.
    :type departure_date: str
    :param number_of_guests: Количество гостей.
    :type number_of_guests: int
    :param number_of_rooms: Количество комнат.
    :type number_of_rooms: int
    :param min_price: Минимальная стоимость.
    :type min_price: float
    :param max_price: Максимальная стоимость.
    :type max_price: float
    :param user_id: Идентификатор пользователя
    :type user_id: int
    :return: Список отелей, отсортированных по отзывам пользователей (List[Hotel]) / описание ошибки (str).
    :rtype: Union[List[Hotel], str]
    """
    sort_by = "bayesian_review_score"
    response_result = search_hotels(
        city_name,
        arrival_date,
        departure_date,
        number_of_guests,
        number_of_rooms,
        min_price,
        max_price,
        sort_by=sort_by,
    )

    return result_handler(response_result, user_id, sort_by)


def price_lowest_first(
    city_name: str,
    arrival_date: str,
    departure_date: str,
    number_of_guests: int,
    number_of_rooms: int,
    min_price: float,
    max_price: float,
    user_id: int,
) -> Union[List[Hotel], str]:
    """
    Получает список отелей, отсортированных по цене.
    :param city_name: Название города.
    :type city_name: str
    :param arrival_date: Дата заезда.
    :type arrival_date: str
    :param departure_date: Дата выезда.
    :type departure_date: str
    :param number_of_guests: Количество гостей.
    :type number_of_guests: int
    :param number_of_rooms: Количество комнат.
    :type number_of_rooms: int
    :param min_price: Минимальная стоимость.
    :type min_price: float
    :param max_price: Максимальная стоимость.
    :type max_price: float
    :param user_id: Идентификатор пользователя
    :type user_id: int
    :return: Список отелей, отсортированных по цене (List[Hotel]) / описание ошибки (str).
    :rtype: Union[List[Hotel], str]
    """
    sort_by = "price"
    response_result = search_hotels(
        city_name,
        arrival_date,
        departure_date,
        number_of_guests,
        number_of_rooms,
        min_price,
        max_price,
        sort_by=sort_by,
    )

    return result_handler(response_result, user_id, sort_by)


def result_handler(
    response_result: Union[Dict[str, Any], str],
    user_id: int,
    sort_by: str,
) -> Union[List[Hotel], str]:
    """
    Формирует список объектов класса Hotel из ответа API.
    Добавляет информацию о каждом найденном отеле в базу данных.
    :param response_result: Ответ API (Dict[str, Any]) / описание ошибки (str).
    :type response_result: Union[Dict[str, Any], str]
    :param user_id: Идентификатор пользователя
    :type user_id: int
    :param sort_by: Метод сортировки отелей
    :type sort_by: str
    :return: Список объектов класса Hotel (List[Hotel]) / описание ошибки (str).
    :rtype: Union[List[Hotel], str]
    :raise DataError: Если по введенным пользователем данным не нашлось отелей.
    """

    try:
        if not isinstance(response_result, dict):
            raise DataError

        response_data = response_result.get("data")

        if not isinstance(response_data, dict):
            raise DataError

        hotels_list = response_data.get("hotels")

        if not hotels_list:
            raise DataError

        returned_result = []

        for i_hotel in hotels_list:
            accessibility_label = i_hotel.get("accessibilityLabel")
            hotel_id = i_hotel.get("hotel_id")

            i_hotel_property = i_hotel.get("property")

            if not isinstance(i_hotel_property, dict):
                raise DataError

            hotel_name = i_hotel_property.get("name")
            check_in_date = i_hotel_property.get("checkinDate")
            check_out_date = i_hotel_property.get("checkoutDate")
            latitude = i_hotel_property.get("latitude")
            longitude = i_hotel_property.get("longitude")

            i_hotel_price = i_hotel_property.get("priceBreakdown")

            if not isinstance(i_hotel_price, dict):
                raise DataError

            i_hotel_gross_price = i_hotel_price.get("grossPrice", {})
            i_hotel_gross_price_value = i_hotel_gross_price.get("value", 0)
            currency = i_hotel_gross_price.get("currency", "-")

            i_hotel_excluded_price = i_hotel_price.get("excludedPrice", {})
            i_hotel_excluded_price_value = i_hotel_excluded_price.get("value", 0)

            price = i_hotel_gross_price_value + i_hotel_excluded_price_value

            hotel_url = get_hotel_details(hotel_id, check_in_date, check_out_date)
            photo_urls = get_hotel_photos(hotel_id)

            returned_result.append(
                Hotel(
                    hotel_name,
                    hotel_url,
                    accessibility_label,
                    price,
                    currency,
                    check_in_date,
                    check_out_date,
                    photo_urls,
                    latitude,
                    longitude,
                )
            )

            try:
                HotelDB.create(
                    search_type=sort_by,
                    hotel_name=hotel_name,
                    hotel_url=hotel_url,
                    hotel_description=accessibility_label,
                    hotel_price=price,
                    price_currency=currency,
                    hotel_latitude=latitude,
                    hotel_longitude=longitude,
                    hotel_photo="; ".join(photo_urls),
                    user=user_id,
                )

            except IntegrityError:
                continue

        return returned_result

    except DataError:
        return "По вашим данным не нашлось отелей."
