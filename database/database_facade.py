from typing import Type, Any, Union

from peewee import Model, DoesNotExist

from database.models import UserDB, HotelDB


class DatabaseFacade:
    """
    Фасад для работы с базой данных через модели Peewee.
    Позволяет выполнять базовые операции выборки и добавления записей,
    а также получать пользователя по user_id (только для UserDB).

    Args:
        model (Type[Model]): Класс модели Peewee, с которой работает фасад
    """

    def __init__(self, model: Type[Model]) -> None:
        """
        Инициализация фасада с указанием модели.
        :param model: Модель Peewee для операций с базой данных
        :type model: Type[Model]
        :return: None
        """
        self.model: Type[Model] = model

    def get(self) -> Any:
        """
        Получает все записи модели.
        :return: Записи модели
        :rtype: Any
        """
        return self.model.select()

    def add(self, **kwargs) -> Model:
        """
        Добавляет новую запись в базу.
        :param kwargs: Поля и значения для создания записи
        :return: Созданный объект модели
        :rtype: Model
        """
        return self.model.create(**kwargs)

    def get_by_user_id(self, user_id: int) -> Union[UserDB, str, None]:
        """
        Получает пользователя по user_id.
        Метод доступен только для модели UserDB.
        Если запись не найдена, возвращает None.
        :param user_id: Идентификатор пользователя
        :type user_id: int
        :return: Объект пользователя или None / предупреждение, если метод был вызван не для модели UserDB
        :rtype: Union[UserDB, str, None]
        """
        if self.model != UserDB:
            return "Метод get_by_user_id может быть вызван только для класса UserDB"
        try:
            return UserDB.get(UserDB.user_id == user_id)
        except DoesNotExist:
            return None


user_facade = DatabaseFacade(UserDB)
hotel_facade = DatabaseFacade(HotelDB)
