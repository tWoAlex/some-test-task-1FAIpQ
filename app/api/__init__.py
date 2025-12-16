from fastapi import APIRouter

from .contacts.views import router as contacts_router
from .leads.views import router as leads_router
from .operators.views import router as operators_router
from .sources.views import router as sources_router


router = APIRouter()
router.include_router(contacts_router, prefix='/contacts')
router.include_router(leads_router, prefix='/leads')
router.include_router(operators_router, prefix='/operators')
router.include_router(sources_router, prefix='/sources')
