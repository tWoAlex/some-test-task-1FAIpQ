from dependency_injector.containers import DeclarativeContainer, WiringConfiguration
from dependency_injector.providers import Factory, Object, Singleton

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.config import config
from app.services import ContactService, LeadService, OperatorService, SourceService
from app.storage.sqlite.repos import (
    SQLiteContactRepository,
    SQLiteLeadRepository,
    SQLiteOperatorRepository,
    SQLiteSourceRepository
)
from app.storage.models import Base


class Container(DeclarativeContainer):
    """ Контейнер с зависимостями """

    wiring_config = WiringConfiguration(
        modules=(
            'app.main',
            'app.services.contacts',
            'app.services.leads',
            'app.services.operators',
            'app.services.sources',
        )
    )

    # Подключение к БД
    db_engine = Singleton(
        create_async_engine,
        url=f'sqlite+aiosqlite:///{config.sqlite_path}'
    )
    db_sessionmaker = Singleton(
        async_sessionmaker, bind=db_engine
    )
    db_session = Factory(db_sessionmaker)
    metadata = Object(Base.metadata)

    # Репозитории
    operator_repo = Factory(SQLiteOperatorRepository, session=db_session)
    source_repo = Factory(SQLiteSourceRepository, session=db_session)
    lead_repo = Factory(SQLiteLeadRepository, session=db_session)
    contact_repo = Factory(SQLiteContactRepository, session=db_session)

    # Сервисы
    operator_service = Factory(OperatorService, repo=operator_repo)
    source_service = Factory(SourceService, repo=source_repo)
    contact_service = Factory(
        ContactService,
        lead_repo=lead_repo,
        source_repo=source_repo,
        contact_repo=contact_repo
    )
    lead_service = Factory(
        LeadService,
        lead_repo=lead_repo,
        contact_repo=contact_repo
    )
