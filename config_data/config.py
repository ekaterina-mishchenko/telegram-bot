"""
Конфигурационный модуль config загружает и валидирует переменные окружения из файла .env,
необходимые для работы бота и интеграции с внешними сервисами, определяет набор стандартных и пользовательских команд.

Требования:
- Файл .env с необходимыми переменными.
- Установленный пакет python-dotenv.

Переменные окружения:
- BOT_TOKEN — токен Telegram-бота
- RAPID_API_KEY — ключ доступа к RapidAPI
- RAPID_API_HOST_BOOKING_COM — адрес API Booking.com
- RAPID_API_HOST_WEATHER — адрес API Weather

Команды:
- DEFAULT_COMMANDS — стандартные команды бота
- CUSTOM_COMMANDS  — пользовательские команды бота
"""

import os
from dotenv import load_dotenv, find_dotenv

if not find_dotenv():
    exit("Переменные окружения не загружены т.к отсутствует файл .env")
else:
    load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if BOT_TOKEN is None:
    exit("BOT_TOKEN отсутствует в переменных окружения")

RAPID_API_KEY = os.getenv("RAPID_API_KEY")
if RAPID_API_KEY is None:
    exit("Ключ от API отсутствует в переменных окружения")

RAPID_API_HOST_BOOKING_COM = os.getenv("RAPID_API_HOST_BOOKING_COM")
if RAPID_API_HOST_BOOKING_COM is None:
    exit(
        "IP-адрес сервера, на котором размещен API Booking.com, отсутствует в переменных окружения"
    )

RAPID_API_HOST_WEATHER = os.getenv("RAPID_API_HOST_WEATHER")
if RAPID_API_HOST_WEATHER is None:
    exit(
        "IP-адрес сервера, на котором размещен API Weather, отсутствует в переменных окружения"
    )

DEFAULT_COMMANDS = (
    ("start", "Запустить бота"),
    ("input_information", "Ввести информацию для поиска"),
    ("help", "Вывести справку о доступных командах бота"),
    ("history", "Вывести историю запросов и поиска отелей"),
    ("finish", "Завершить работу"),
)
CUSTOM_COMMANDS = (
    ("low_price", "Отобразить список самых доступных отелей в городе"),
    (
        "guest_rating",
        "Отобразить список самых популярных отелях в городе",
    ),
    (
        "best_deal",
        "Отобразить список отелей, находящихся ближе всего к центру города",
    ),
    (
        "event_search",
        "Отобразить список развлекательных мероприятий в городе в указанный период",
    ),
    ("weather_forecast", "Отобразить погоду в городе в указанный период"),
)
