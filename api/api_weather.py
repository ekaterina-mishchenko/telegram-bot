import requests
from json import dump

from requests import HTTPError

from config_data.config import (
    RAPID_API_KEY,
    RAPID_API_HOST_HOTELS,
    RAPID_API_HOST_WEATHER,
)


class DataError(Exception):
    pass


class Weather:

    def __init__(self, day_part_name, narrative):
        self.day_part_name = day_part_name
        self.narrative = narrative

    def __str__(self) -> str:
        return f"*{self.day_part_name}*\n{self.narrative}"


def api_meta_request(method_name, querystring):
    url = f"https://{RAPID_API_HOST_HOTELS}/api/v1/meta/{method_name}"
    headers = {
        "x-rapidapi-key": RAPID_API_KEY,
        "x-rapidapi-host": RAPID_API_HOST_HOTELS,
    }

    try:
        response = requests.get(url, headers=headers, params=querystring)
        return response.json()

    except HTTPError as error:
        return f"Ошибка от API: {error}."

    except Exception as exc:
        return f"Непредвиденная ошибка: {exc}."


def location_to_lat_long(city_name):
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


def api_weather_forecast_request(city_name, days):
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

        with open("weather.json", "w") as file:
            dump(response_result, file, indent=4)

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
