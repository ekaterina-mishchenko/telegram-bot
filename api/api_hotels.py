import requests
from json import dump

from requests import HTTPError

from config_data.config import RAPID_API_KEY, RAPID_API_HOST_HOTELS


class DataError(Exception):
    pass


class Hotel:

    def __init__(
        self,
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
    ):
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
        return (
            f"*{self.hotel_name}*\n"
            f"Ссылка на бронирование: {self.hotel_url}\n"
            f"Описание: {self.accessibility_label}\n\n"
            f"Цена: {self.price} {self.currency}\n\n"
            f"Дата заезда: {self.check_in_date}\n"
            f"Дата выезда: {self.check_out_date}\n\n"
            # f"Фотографии: {self.photo_urls}\n\n"
            f"Координаты: {self.latitude}, {self.longitude}\n"
        )


def api_hotels_request(method_name, querystring):
    url = f"https://{RAPID_API_HOST_HOTELS}/api/v1/hotels/{method_name}"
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


def search_destination(city_name):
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


def get_hotel_photos(hotel_id):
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


def get_hotel_details(hotel_id, check_in_date, check_out_date):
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
    city_name,
    arrival_date,
    departure_date,
    number_of_guests,
    number_of_rooms,
    min_price,
    max_price,
    sort_by,
):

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
    city_name,
    arrival_date,
    departure_date,
    number_of_guests,
    number_of_rooms,
    min_price,
    max_price,
):

    response_result = search_hotels(
        city_name,
        arrival_date,
        departure_date,
        number_of_guests,
        number_of_rooms,
        min_price,
        max_price,
        sort_by="distance",
    )

    return result_handler(response_result)


def best_reviewed_first(
    city_name,
    arrival_date,
    departure_date,
    number_of_guests,
    number_of_rooms,
    min_price,
    max_price,
):

    response_result = search_hotels(
        city_name,
        arrival_date,
        departure_date,
        number_of_guests,
        number_of_rooms,
        min_price,
        max_price,
        sort_by="bayesian_review_score",
    )

    return result_handler(response_result)


def price_lowest_first(
    city_name,
    arrival_date,
    departure_date,
    number_of_guests,
    number_of_rooms,
    min_price,
    max_price,
):

    response_result = search_hotels(
        city_name,
        arrival_date,
        departure_date,
        number_of_guests,
        number_of_rooms,
        min_price,
        max_price,
        sort_by="price",
    )

    return result_handler(response_result)


def result_handler(response_result):
    with open("hotels.json", "w") as file:
        dump(response_result, file, indent=4)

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
            i_hotel_excluded_price = i_hotel_price.get("excludedPrice", {})

            if not i_hotel_gross_price:
                i_hotel_gross_price = 0
            else:
                currency = i_hotel_gross_price.get("currency")
                i_hotel_gross_price = i_hotel_gross_price.get("value", 0)

            if not i_hotel_excluded_price:
                i_hotel_excluded_price = 0
            else:
                i_hotel_excluded_price = i_hotel_excluded_price.get("value", 0)

            price = i_hotel_gross_price + i_hotel_excluded_price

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

        return returned_result

    except DataError:
        return "По вашим данным не нашлось отелей."
