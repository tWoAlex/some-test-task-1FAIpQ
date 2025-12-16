from pydantic import BaseModel

from app.domain.models import Contact


class ExistingContact(Contact):
    """ Модель обращения для представления в API """


class ExistingContacts(BaseModel):
    """ Список обращений для представления в API """

    contacts: list[ExistingContact]
