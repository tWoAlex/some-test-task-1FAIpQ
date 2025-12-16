from datetime import datetime, timezone
from uuid import UUID, uuid7

from pydantic import BaseModel, Field as f, field_validator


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

        # Начинается с '+', как в типовом международном формате.
        if not value.startswith('+'):
            raise ValueError("Phone number should start with '+'")

        # Проверяем разрешённые символы
        allowed_separators = ' -'
        clean_number = '+'
        for char in value[1:]:
            if char.isdigit():
                clean_number += char
                continue
            if char in allowed_separators:
                continue
            raise ValueError(f"Phone number should not contain '{char}' symbol")

        # Согласно международным форматам, номер не бывает короче 10-и цифр
        if len(clean_number) < 11:
            raise ValueError("Phone number cannot be shorter than 10 digits")

        # Согласно международным форматам, номер не бывает длиннее 18-и цифр
        if len(clean_number) > 19:
            raise ValueError("Phone number cannot be shorter than 18 digits")
        return clean_number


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
