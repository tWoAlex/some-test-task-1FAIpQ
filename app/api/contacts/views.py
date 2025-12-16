from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, HTTPException, status

from app.containers import Container
from app.services import ContactService
from .schemas import NewContact, ExistingContact


router = APIRouter()


@router.post(
    path='/',
    status_code=status.HTTP_201_CREATED,
    summary="Создать обращение"
)
@inject
async def create_contact(
    data: NewContact,
    contact_service: ContactService = Depends(Provide[Container.contact_service])
) -> ExistingContact:
    try:
        new_contact = await contact_service.register(phone=data.phone, source_id=data.source_id)
        return ExistingContact(**new_contact.model_dump())
    except LookupError:
        raise HTTPException(
            status_code=status.HTTP_507_INSUFFICIENT_STORAGE,
            detail="No free operators for this source"
        )
