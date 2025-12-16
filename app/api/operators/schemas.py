from pydantic import BaseModel, Field as f

from app.domain.models import Operator as DomainOperator


class NewOperator(BaseModel):
    """ Модель оператора для создания нового """

    description: str = f(min_length=3)
    """ Описание """

    is_active: bool = f(default=True)
    """ Активен ли """

    load_limit: int = f(gt=0)
    """ Максимум одновременных обращений в работе """


class ExistingOperator(DomainOperator):
    """ Модель оператора для представления в API """


class ExistingOperators(BaseModel):
    """ Список операторов для представления в API """

    operators: list[ExistingOperator]
