from uuid import UUID

from app.domain.models import Contact, Lead
from app.storage.abstract_repos import AbstractContactRepository, AbstractLeadRepository


class LeadService:
    """ Сервис управления лидами """

    def __init__(self, lead_repo: AbstractLeadRepository, contact_repo: AbstractContactRepository):
        self._lead_repo = lead_repo
        self._contact_repo = contact_repo

    async def list_all(self) -> list[Lead]:
        """ Список всех лидов """

        return await self._lead_repo.get_all()

    async def get_contacts(self, lead_id: UUID) -> list[Contact]:
        """ Список всех обращений лида """

        return await self._contact_repo.get_contacts(lead_id, only_active=False)

    async def get_active_contacts(self, lead_id: UUID) -> list[Contact]:
        """ Список активных обращений лида """

        return await self._contact_repo.get_contacts(lead_id, only_active=True)
