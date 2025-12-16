from uuid import UUID

from pydantic import BaseModel, Field as f

from app.domain.models import Source


class NewSource(BaseModel):
    """ Модель источника для создания нового """

    description: str = f(min_length=3)
    """ Описание """


class ExistingSource(Source):
    """ Модель источника для представления в ответах API """


class NewOperator(BaseModel):
    """ Модель оператора для добавления к источнику """

    operator_id: UUID
    """ ID оператора """

    weight: int = f(gt=0)


class UpdatedOperator(BaseModel):
    """ Модель оператора для обновления его соответствия источнику """

    weight: int = f(gt=0)


class OperatorWithWeight(BaseModel):
    """ Модель оператора и его веса для представления в API """

    description: str
    """ Описание """

    is_active: bool
    """ Активен ли """

    load_limit: int
    """ Максимум одновременных обращений в работе """

    weight: int
    """ Вес оператора для текущего источника """


class OperatorsWithWeights(BaseModel):
    """ Список операторов и их "веса" для представления в API """

    operators: list[OperatorWithWeight]
