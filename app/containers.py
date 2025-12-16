from dependency_injector.containers import DeclarativeContainer, WiringConfiguration
from dependency_injector.providers import Factory, Singleton

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.config import config


class Container(DeclarativeContainer):
    """ Контейнер с зависимостями """

    wiring_config = WiringConfiguration()

    db_engine = Singleton(
        create_async_engine,
        url=f'sqlite+aiosqlite:///{config.sqlite_path}'
    )
    db_sessionmaker = Singleton(
        async_sessionmaker, bind=db_engine
    )
    session = Factory(db_sessionmaker)
