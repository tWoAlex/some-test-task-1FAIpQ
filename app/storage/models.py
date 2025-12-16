from datetime import datetime
from uuid import UUID

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, declared_attr


class Base(DeclarativeBase):
    """ Базовый класс для моделей БД """

    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()


class Source(Base):
    """ Источник обращений """

    id: Mapped[UUID] = mapped_column(primary_key=True)
    """ ID источника """

    description: Mapped[str] = mapped_column(nullable=False, unique=True)
    """ Описание """


class Operator(Base):
    """ Оператор """

    id: Mapped[UUID] = mapped_column(primary_key=True)
    """ ID оператора """

    description: Mapped[str] = mapped_column(nullable=False, unique=True)
    """ Описание """

    is_active: Mapped[bool] = mapped_column(nullable=False)
    """ Активен ли """

    load_limit: Mapped[int] = mapped_column(nullable=False)
    """ Максимум одновременных обращений в работе """


class Weight(Base):
    """ Вес оператора для источника """

    source_id: Mapped[UUID] = mapped_column(primary_key=True)
    """ ID источника """

    operator_id: Mapped[UUID] = mapped_column(primary_key=True)
    """ ID оператора """

    value: Mapped[int] = mapped_column(nullable=False)
    """ Вес """


class Lead(Base):
    """ Лид """

    id: Mapped[UUID] = mapped_column(primary_key=True)
    """ ID лида """

    phone: Mapped[str] = mapped_column(nullable=False, unique=True)
    """ Номер телефона """


class Contact(Base):
    """ Контакт """

    id: Mapped[UUID] = mapped_column(primary_key=True)
    """ ID контакта """

    date: Mapped[datetime] = mapped_column(nullable=False)
    """ Дата контакта (по Гринвичу) """

    lead_id: Mapped[UUID] = mapped_column(nullable=False)
    """ ID лида """

    source_id: Mapped[UUID] = mapped_column(nullable=False)
    """ ID источника """

    operator_id: Mapped[UUID] = mapped_column(nullable=False)
    """ ID оператора """

    processed: Mapped[bool] = mapped_column(nullable=False)
    """ Обработан """
