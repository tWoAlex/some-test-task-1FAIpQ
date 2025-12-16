from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.models import (
    Contact as DomainContact,
    Lead as DomainLead,
    Operator as DomainOperator,
    Source as DomainSource
)


class AbstractOperatorRepository(ABC):
    """ Репозиторий операторов """

    @abstractmethod
    async def put(self, operator: DomainOperator) -> None:
        """ Добавить/обновить оператора """

    @abstractmethod
    async def get(self, operator_id: UUID) -> DomainOperator | None:
        """ Получить оператора по ID """

    @abstractmethod
    async def get_all(self) -> list[DomainOperator]:
        """ Получить всех операторов """

    @abstractmethod
    async def delete(self, operator_id: UUID) -> None:
        """ Удалить оператора """


class AbstractSourceRepository(ABC):
    """ Репозиторий источников """

    @abstractmethod
    async def put(self, source: DomainSource) -> None:
        """ Добавить/обновить источник """

    @abstractmethod
    async def get(self, source_id: UUID) -> DomainSource | None:
        """ Получить источник по ID """

    @abstractmethod
    async def add_operator(self, source_id: UUID, operator_id: UUID, weight: int) -> None:
        """ Установить вес оператора """

    @abstractmethod
    async def delete_operator(self, source_id: UUID, operator_id: UUID) -> None:
        """ Удалить оператора для источника """

    @abstractmethod
    async def get_operators(self, source_id: UUID) -> list[tuple[DomainOperator, int]]:
        """ Получить операторов и развесовки """

    @abstractmethod
    async def get_free_operators(self, source_id: UUID) -> list[tuple[DomainOperator, int]]:
        """ Получить свободных операторов и развесовки """

    @abstractmethod
    async def delete(self, source_id: UUID) -> None:
        """ Удалить источник """


class AbstractLeadRepository(ABC):
    """ Репозиторий лидов """

    @abstractmethod
    async def put(self, lead: DomainLead) -> None:
        """ Добавить/обновить лида """

    @abstractmethod
    async def get(self, lead_id: UUID) -> DomainLead | None:
        """ Получить лида по ID """

    @abstractmethod
    async def get_all(self) -> list[DomainLead]:
        """ Получить всех лидов """

    @abstractmethod
    async def get_by_phone(self, phone: str) -> DomainLead | None:
        """ Получить лида по номеру телефона """

    @abstractmethod
    async def delete(self, lead_id: UUID) -> None:
        """ Удалить лида """


class AbstractContactRepository(ABC):
    """ Репозиторий контактов """

    async def put(self, contact: DomainContact) -> None:
        """ Добавить/обновить контакт """

    async def get(self, contact_id: UUID) -> DomainContact:
        """ Получить контакт по ID """

    async def get_contacts(self, lead_id: UUID, only_active: bool = True) -> list[DomainContact]:
        """ Получить все активные обращения лида """

    async def delete(self, contact_id: UUID) -> None:
        """ Удалить контакт """
