"""
Пакет custom_handlers предоставляет обработчики пользовательских команд бота:
- low_price: поиск самых доступных отелей (по минимальной цене за проживание)
- guest_rating: поиск самых популярных отелях (по рейтингу пользователей)
- best_deal: поиск отелей, находящихся ближе всего к центру города
- event_search: поиск развлекательных мероприятий
- weather_forecast: запрос прогноза погоды
"""

from . import low_price
from . import guest_rating
from . import best_deal
from . import event_search
from . import weather_forecast


__all__ = [
    "low_price",
    "guest_rating",
    "best_deal",
    "event_search",
    "weather_forecast",
]
