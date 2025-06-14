"""
Модуль для работы с внешними API по поиску геолокации и получению прогноза погоды в данной точке.

Функционал:
- Получение координат города через API Booking.com (RapidAPI)
- Запрос прогноза погоды по координатам через API Weather (RapidAPI)
- Формирование объектов Weather с прогнозом погоды для каждого периода времени
- Обработка ошибок и возврат информативных сообщений

Классы:
- DataError: Исключение для ошибок данных, полученных от API сайта
- Weather: Класс для хранения и форматирования прогноза погоды

Функции:
- api_meta_request: Выполняет универсальный запрос к API Booking.com
- location_to_lat_long: Преобразует название города в географические координаты (широта, долгота)
- api_weather_forecast_request: Получает прогноз погоды на заданное число дней для указанного города

Требует переменные окружения:
- RAPID_API_KEY — ключ доступа к RapidAPI
- RAPID_API_HOST_BOOKING_COM — адрес API Booking.com
- RAPID_API_HOST_WEATHER — адрес API Weather
"""

import requests
from typing import Any, Dict, List, Tuple, Union

from requests import HTTPError

from config_data.config import (
    RAPID_API_KEY,
    RAPID_API_HOST_BOOKING_COM,
    RAPID_API_HOST_WEATHER,
)


class DataError(Exception):
    """
    Дочерний класс DataError - исключение, возникающее при ошибках обработки данных, полученных от API сайта.
    """

    pass


class Weather:
    """
    Базовый класс для хранения и форматирования прогноза погоды.

    Args:
        day_part_name (str): Название времени суток ('Day' / 'Night')
        narrative (str): Описание прогноза погоды на определенный период времени
    """

    def __init__(self, day_part_name: str, narrative: str) -> None:
        """
        Инициализирует переменные, содержащие информацию о прогнозе погоды на определенный период времени.
        :param day_part_name: Название времени суток ('Day' / 'Night').
        :type day_part_name: str
        :param narrative: Описание прогноза погоды на определенный период времени.
        :type narrative: str
        :return None
        """
        self.day_part_name = day_part_name
        self.narrative = narrative

    def __str__(self) -> str:
        """
        Выводит прогноз погоды на определенный период времени.
        :return: Период времени и прогноз погоды.
        :rtype: str
        """
        return f"*{self.day_part_name}*\n{self.narrative}"


def api_meta_request(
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
    url = f"https://{RAPID_API_HOST_BOOKING_COM}/api/v1/meta/{method_name}"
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


def location_to_lat_long(city_name: str) -> Union[Tuple[float, float], str]:
    """
    Преобразует название города в географические координаты (широта, долгота).
    :param city_name: Название города.
    :type city_name: str
    :return: Кортеж, содержащий широту и долготу города (Tuple[float, float]) / описание ошибки (str).
    :rtype: Union[Tuple[float, float], str]
    :raise DataError: Если город не найден.
    """
    querystring = {"query": city_name}
    response_result = api_meta_request(
        method_name="locationToLatLong", querystring=querystring
    )

    try:
        if not isinstance(response_result, dict):
            raise DataError

        response_data = response_result.get("data", [])

        if not response_data:
            raise DataError

        location_data = response_data[0]
        location_geometry = location_data.get("geometry", {})

        if not location_geometry:
            raise DataError

        location = location_geometry.get("location", {})

        if not location:
            raise DataError

        latitude = location.get("lat")
        longitude = location.get("lng")
        return latitude, longitude

    except DataError:
        return "Город не найден."


def api_weather_forecast_request(
    city_name: str, days: int
) -> Union[List[Weather], str]:
    """
    Получает прогноз погоды на заданное число дней для указанного города.
    :param city_name: Название города.
    :type city_name: str
    :param days: Количество дней.
    :type days: int
    :return: Список объектов класса Weather (List[Weather]) / описание ошибки (str).
    :rtype: Union[List[Weather], str]
    :raise DataError: Если нет данных о погоде в этом регионе.
    :raise HTTPError: При возникновении ошибки во время получения ответа от API сайта.
    :raise Exception: При возникновении любой другой ошибки.
    """
    location = location_to_lat_long(city_name)

    if isinstance(location, str):
        return location

    lat, lng = location

    url = (
        f"https://{RAPID_API_HOST_WEATHER}/weather/weather/{lat}/{lng}/forecast/{days}"
    )
    headers = {
        "x-rapidapi-key": RAPID_API_KEY,
        "x-rapidapi-host": RAPID_API_HOST_WEATHER,
    }

    try:
        response = requests.get(url, headers=headers)
        response_result = response.json()

        if not isinstance(response_result, dict):
            raise DataError

        response_data = response_result.get("data")

        if not isinstance(response_data, dict):
            raise DataError

        day_part = response_data.get("daypart")

        if not (
            isinstance(day_part, list) and day_part and isinstance(day_part[0], dict)
        ):
            raise DataError

        day_part_name = day_part[0].get("daypartName", [])
        narrative = day_part[0].get("narrative", [])
        min_len = min(len(day_part_name), len(narrative))

        returned_result = [
            Weather(day_part_name[i_day], narrative[i_day])
            for i_day in range(min_len)
            if day_part_name[i_day] is not None or narrative[i_day] is not None
        ]

        return returned_result

    except DataError:
        return "Нет данных о погоде в этом регионе."

    except HTTPError as error:
        return f"Ошибка от API: {error}."

    except Exception as exc:
        return f"Непредвиденная ошибка: {exc}."
