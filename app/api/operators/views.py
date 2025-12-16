from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, status

from app.containers import Container
from app.services import OperatorService
from .schemas import ExistingOperator, ExistingOperators, NewOperator


router = APIRouter()


@router.post(
    path='/',
    status_code=status.HTTP_201_CREATED,
    summary="Создать оператора"
)
@inject
async def create_operator(
    data: NewOperator,
    operator_service: OperatorService = Depends(Provide[Container.operator_service])
) -> ExistingOperator:
    new_operator = await operator_service.register(
        description=data.description,
        is_active=data.is_active,
        load_limit=data.load_limit
    )
    return ExistingOperator(**new_operator.model_dump())


@router.get(
    path='/',
    status_code=status.HTTP_200_OK,
    summary="Список операторов"
)
@inject
async def list_operators(
    operator_service: OperatorService = Depends(Provide[Container.operator_service])
) -> ExistingOperators:
    operators = await operator_service.list_all()
    return ExistingOperators(
        operators=[
            ExistingOperator(**operator.model_dump())
            for operator in operators
        ]
    )
