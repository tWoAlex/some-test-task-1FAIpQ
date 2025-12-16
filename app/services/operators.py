from app.domain.models import Operator
from app.storage.abstract_repos import AbstractOperatorRepository


class OperatorService:
    """ Сервис управления операторами """

    def __init__(self, repo: AbstractOperatorRepository):
        self._repo = repo

    async def register(self, description: str, is_active: bool, load_limit: int) -> Operator:
        """ Добавить оператора """

        new_operator = Operator(
            description=description,
            is_active=is_active,
            load_limit=load_limit
        )
        await self._repo.put(new_operator)
        return new_operator

    async def list_all(self) -> list[Operator]:
        """ Список операторов """

        return await self._repo.get_all()
