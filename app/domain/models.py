from datetime import datetime, timezone
from uuid import UUID, uuid7

from pydantic import BaseModel, Field as f, field_validator

from app.domain.utils import validate_phone as domain_phone_validation


class Operator(BaseModel):
    """ Оператор """

    id: UUID = f(default_factory=uuid7)
    """ ID оператора """

    description: str = f(min_length=3)
    """ Описание """

    is_active: bool = f(default=True)
    """ Активен ли """

    load_limit: int = f(gt=0)
    """ Максимум одновременных обращений в работе """


class Source(BaseModel):
    """ Источник обращений """

    id: UUID = f(default_factory=uuid7)
    """ ID источника """

    description: str = f(min_length=3)
    """ Описание """


class Lead(BaseModel):
    """ Лид """

    id: UUID = f(default_factory=uuid7)
    """ ID лида """

    phone: str
    """ Номер телефона """

    # О валидации на фронте уточнения в задании нет,
    # значит данные могут поступать и с API,
    # поэтому добавляю ручную валидацию

    @field_validator('phone', mode='before')
    @classmethod
    def validate_phone(cls, value: str):
        """ Проверка корректности номера телефона """
        return domain_phone_validation(value)


class Contact(BaseModel):
    """ Контакт с лидом """

    id: UUID = f(default_factory=uuid7)
    """ ID контакта """

    date: datetime = f(default_factory=lambda: datetime.now(tz=timezone.utc).replace(tzinfo=None))
    """ Дата контакта (по Гринвичу) """

    lead: Lead
    """ Лид """

    source: Source
    """ Источник """

    operator: Operator
    """ Назначенный оператор """

    processed: bool = f(default=False)
    """ Обработан """
