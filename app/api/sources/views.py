from uuid import UUID

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, status

from app.domain.models import Source as DomainSource
from app.containers import Container
from app.services import SourceService
from .schemas import (
    ExistingSource,
    NewOperator,
    NewSource,
    OperatorsWithWeights,
    OperatorWithWeight,
    UpdatedOperator
)


router = APIRouter()


@router.post(
    path='/',
    status_code=status.HTTP_201_CREATED,
    summary="Добавить источник"
)
@inject
async def create_source(
    data=NewSource,
    source_service: SourceService = Depends(Provide[Container.source_service])
) -> ExistingSource:
    new_source = await source_service.register(description=data.description)
    return ExistingSource(**new_source.model_dump())


@router.get(
    path='/{source_id}/operators',
    status_code=status.HTTP_200_OK,
    summary="Список операторов"
)
@inject
async def get_operators(
    source_id: UUID,
    source_service: SourceService = Depends(Provide[Container.source_service])
):
    return OperatorsWithWeights(
        operators=[
            OperatorWithWeight(
                weight=weight, **operator.model_dump()
            )
            for operator, weight in await source_service.list_operators(source_id)
        ]
    )


@router.post(
    path='/{source_id}/operators',
    status_code=status.HTTP_201_CREATED,
    summary="Добавить оператора"
)
@inject
async def add_operator(
    source_id: UUID,
    data: NewOperator,
    source_service: SourceService = Depends(Provide[Container.source_service])
):
    await source_service.add_operator(
        source_id=source_id,
        operator_id=data.operator_id,
        weight=data.weight
    )


@router.patch(
    path='/{source_id}/operators/{operator_id}',
    status_code=status.HTTP_200_OK,
    summary="Обновить оператора"
)
@inject
async def update_weight(
    source_id: UUID,
    operator_id: UUID,
    data: UpdatedOperator,
    source_service: SourceService = Depends(Provide[Container.source_service])
):
    await source_service.update_operator(
        source_id=source_id,
        operator_id=operator_id,
        weight=data.weight
    )


@router.delete(
    path='/{source_id}/operators/{operator_id}',
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить оператора"
)
@inject
async def delete_operator(
    source_id: UUID,
    operator_id: UUID,
    source_service: SourceService = Depends(Provide[Container.source_service])
):
    await source_service.delete_operator(source_id=source_id, operator_id=operator_id)
