from random import randint
from uuid import UUID

from app.domain.models import Contact, Lead, Operator
from app.storage.abstract_repos import AbstractContactRepository, AbstractLeadRepository, AbstractSourceRepository


def choose_operator(operators: list[tuple[Operator, int]]) -> Operator:
    """ Выбрать оператора из списка, учитывая развесовку """

    target_point = randint(1, sum([item[1] for item in operators]))
    for operator, weight in operators:
        if target_point > weight:
            target_point -= weight
        else:
            return operator


class ContactService:
    """ Сервис управления обращениями """

    def __init__(
        self,
        lead_repo: AbstractLeadRepository,
        source_repo: AbstractSourceRepository,
        contact_repo: AbstractContactRepository,
    ):
        self._lead_repo = lead_repo
        self._source_repo = source_repo
        self._contact_repo = contact_repo

    async def register(self, phone: str, source_id: UUID) -> Contact:
        """ Зарегистрировать обращение из источника """

        lead = await self._lead_repo.get_by_phone(phone=phone)
        if lead is None:
            lead = Lead(phone=phone)

        source = await self._source_repo.get(source_id)
        if source is None:
            raise ValueError("This source does not exist")

        free_operators = await self._source_repo.get_free_operators(source_id)
        if not len(free_operators):
            raise LookupError("No free operators")

        operator = choose_operator(free_operators)
        new_contact = Contact(
            lead=lead,
            source=source,
            operator=operator
        )
        await self._contact_repo.put(new_contact)
        return new_contact
