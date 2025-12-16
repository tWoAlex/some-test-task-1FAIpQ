from uuid import UUID

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, status

from app.services import LeadService
from app.containers import Container
from .schemas import ExistingContact, ExistingContacts


router = APIRouter()


@router.get(
    path='/{lead_id}/active_contacts',
    status_code=status.HTTP_200_OK,
    summary="Обращения лида"
)
@inject
async def lead_contacts(
    lead_id: UUID,
    only_active: bool,
    lead_service: LeadService = Depends(Provide[Container.lead_service])
):
    contacts = (
        await lead_service.get_active_contacts(lead_id=lead_id)
        if only_active
        else await lead_service.get_contacts(lead_id=lead_id)
    )
    return ExistingContacts(
        contacts=[
            ExistingContact(
                **contact.model_dump()
            )
            for contact in contacts
        ]
    )
