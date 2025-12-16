from uuid import UUID

from app.domain.models import Operator, Source
from app.storage.abstract_repos import AbstractSourceRepository


class SourceService:
    """ Сервис управления источниками """

    def __init__(self, repo: AbstractSourceRepository):
        self._repo = repo

    async def register(self, description: str) -> Source:
        """ Добавить источник """

        new_source = Source(description=description)
        await self._repo.put(new_source)
        return new_source

    async def list_operators(self, souce_id: UUID) -> list[tuple[Operator, int]]:
        """ Список операторов для источника """

        return await self._repo.get_operators(souce_id)

    async def add_operator(self, source_id: UUID, operator_id: UUID, weight: int) -> None:
        """ Задать для оператора """

        await self._repo.add_operator(source_id=source_id, operator_id=operator_id, weight=weight)

    async def update_operator(self, source_id: UUID, operator_id: UUID, weight: int) -> None:
        """ Обновить вес оператора """

        await self.add_operator(source_id=source_id, operator_id=operator_id, weight=weight)

    async def delete_operator(self, source_id: UUID, operator_id: UUID) -> None:
        """ Удалить оператора для источника """

        await self._repo.delete_operator(source_id=source_id, operator_id=operator_id)
