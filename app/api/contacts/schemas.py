from uuid import UUID

from pydantic import BaseModel, field_validator

from app.domain.models import Contact
from app.domain.utils import validate_phone as domain_phone_validation


class NewContact(BaseModel):
    """ Модель обращения, ожидаемая в запросах на создание """

    phone: str
    """ Номер телефона """

    @field_validator('phone', mode='before')
    @classmethod
    def validate_phone(cls, value: str):
        """ Проверка корректности номера телефона """
        return domain_phone_validation(value)

    source_id: UUID
    """ ID источника """


class ExistingContact(Contact):
    """ Модель обращения, ожидаемая в запросах на создание """
