from abc import ABC
from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.domain.models import (
    Contact as DomainContact,
    Lead as DomainLead,
    Operator as DomainOperator,
    Source as DomainSource
)
from app.storage.models import (
    Contact as DBContact,
    Lead as DBLead,
    Operator as DBOperator,
    Source as DBSource,
    Weight as DBWeight
)
from app.storage.abstract_repos import (
    AbstractContactRepository,
    AbstractLeadRepository,
    AbstractOperatorRepository,
    AbstractSourceRepository
)


class AbstractBaseSQLiteRepository(ABC):
    """ Абстрактный базовый SQLite-репозиторий """

    def __init__(self, session: AsyncSession):
        self._session = session


class SQLiteOperatorRepository(AbstractOperatorRepository, AbstractBaseSQLiteRepository):
    """ Репозиторий операторов """

    async def put(self, operator: DomainOperator) -> None:
        model_data = operator.model_dump()
        id = model_data.pop('id')

        async with self._session.begin():
            await self._session.execute(
                insert(DBOperator)
                .values(id=id, **model_data)
                .on_conflict_do_update(
                    index_elements=['id'],
                    set_=model_data
                )
            )

    async def get(self, operator_id: UUID) -> DomainOperator | None:
        from_db = await self._session.scalar(
            select(DBOperator).where(DBOperator.id == operator_id)
        )
        return DomainOperator(
            id=from_db.id,
            description=from_db.description,
            is_active=from_db.is_active,
            load_limit=from_db.load_limit
        )

    async def get_all(self) -> list[DomainOperator]:
        from_db = await self._session.scalars(select(DBOperator))
        return [
            DomainOperator(
                id=item.id,
                description=item.description,
                is_active=item.is_active,
                load_limit=item.load_limit
            )
            for item in from_db
        ]

    async def delete(self, operator_id: UUID) -> None:
        async with self._session.begin():
            await self._session.execute(
                delete(DBOperator).where(DBOperator.id == operator_id)
            )


class SQLiteSourceRepository(AbstractSourceRepository, AbstractBaseSQLiteRepository):
    """ Репозиторий источников """

    async def put(self, source: DomainSource) -> None:
        model_data = source.model_dump()
        id = model_data.pop('id')

        async with self._session.begin():
            await self._session.execute(
                insert(DBSource)
                .values(id=id, **model_data)
                .on_conflict_do_update(
                    index_elements=['id'],
                    set_=model_data
                )
            )

    async def get(self, source_id: UUID) -> DomainSource | None:
        from_db = await self._session.scalar(
            select(DBSource).where(DBSource.id == source_id)
        )
        return DomainSource(
            id=from_db.id,
            description=from_db.description
        )

    async def add_operator(self, source_id: UUID, operator_id: UUID, weight: int) -> None:
        data = dict(
            source_id=source_id,
            operator_id=operator_id,
            value=weight
        )
        async with self._session.begin():

            source_in_db = await self._session.scalar(select(DBSource).where(DBSource.id == source_id))
            if source_in_db is None:
                raise ValueError(f'Source with id <{source_id}> does not exist')

            operator_in_db = await self._session.scalar(select(DBSource).where(DBSource.id == source_id))
            if operator_in_db is None:
                raise ValueError(f'Operator with id <{operator_id}> does not exist')

            await self._session.execute(
                insert(DBWeight)
                .values(**data)
                .on_conflict_do_update(
                    index_elements=['source_id', 'operator_id'],
                    set_={'value': weight}
                )
            )

    async def delete_operator(self, source_id: UUID, operator_id: UUID) -> None:
        async with self._session.begin():
            await self._session.execute(
                delete(DBWeight)
                .where(
                    DBWeight.source_id == source_id,
                    DBWeight.operator_id == operator_id
                )
            )

    async def get_operators(self, source_id: UUID) -> list[tuple[DomainOperator, int]]:
        subquery = select(DBWeight).where(DBWeight.source_id == source_id).subquery('source_weight')
        DBWeight_aliased = aliased(DBWeight, subquery)

        results = await self._session.execute(
            select(
                DBOperator, DBWeight_aliased.value
            )
            .select_from(subquery)
            .join(DBOperator, DBWeight_aliased.operator_id == DBOperator.id)
        )
        return [
            (
                DomainOperator(
                    id=db_operator.id,
                    description=db_operator.description,
                    is_active=db_operator.is_active,
                    load_limit=db_operator.load_limit
                ),
                db_weight
            )
            for db_operator, db_weight in results.all()
        ]

    async def get_free_operators(self, source_id: UUID) -> list[tuple[DomainOperator, int]]:
        weights_subquery = select(DBWeight).where(DBWeight.source_id == source_id).subquery('source_weight')
        DBWeight_aliased = aliased(DBWeight, weights_subquery)

        active_contacts_subquery = select(DBContact).where(~DBContact.processed).subquery('active_contact')
        DBContact_aliased = aliased(DBContact, active_contacts_subquery)

        free_operators_subquery = (
            select(DBOperator).outerjoin(active_contacts_subquery, DBOperator.id == DBContact_aliased.operator_id)
            .group_by(DBOperator)
            .having(func.count() < DBOperator.load_limit)
            .subquery('free_operator')
        )
        DBOperator_aliased = aliased(DBOperator, free_operators_subquery)

        query = select(DBOperator_aliased, DBWeight_aliased.value).select_from(
            weights_subquery.join(
                free_operators_subquery,
                DBWeight_aliased.operator_id == DBOperator_aliased.id
            )
        )

        results = await self._session.execute(query)
        return [
            (
                DomainOperator(
                    id=db_operator.id,
                    description=db_operator.description,
                    is_active=db_operator.is_active,
                    load_limit=db_operator.load_limit
                ),
                db_weight
            )
            for db_operator, db_weight in results
        ]

    async def delete(self, source_id: UUID) -> None:
        async with self._session.begin():
            await self._session.execute(
                delete(DBSource).where(DBSource.id == source_id)
            )


class SQLiteLeadRepository(AbstractLeadRepository, AbstractBaseSQLiteRepository):
    """ Репозиторий лидов """

    async def put(self, lead: DomainLead) -> None:
        model_data = lead.model_dump()
        id = model_data.pop('id')

        async with self._session.begin():
            await self._session.execute(
                insert(DBLead)
                .values(id=id, **model_data)
                .on_conflict_do_update(
                    index_elements=['id'],
                    set_=model_data
                )
            )

    async def get(self, lead_id: UUID) -> DomainLead | None:
        from_db = await self._session.scalar(
            select(DBLead).where(DBLead.id == lead_id)
        )
        if from_db is None:
            return
        return DomainLead(
            id=from_db.id,
            phone=from_db.phone
        )

    async def get_all(self):
        from_db = await self._session.scalars(select(DBLead))
        return [DomainLead(id=item.id, phone=item.phone) for item in from_db]

    async def get_by_phone(self, phone) -> DomainLead | None:
        from_db = await self._session.scalar(
            select(DBLead).where(DBLead.phone == phone)
        )
        if from_db is None:
            return
        return DomainLead(
            id=from_db.id,
            phone=from_db.phone
        )

    async def delete(self, lead_id: UUID) -> None:
        async with self._session.begin():
            await self._session.execute(
                delete(DBLead).where(DBLead.id == lead_id)
            )


class SQLiteContactRepository(AbstractContactRepository, AbstractBaseSQLiteRepository):
    """ Репозиторий контактов """

    async def put(self, contact: DomainContact) -> None:
        id = contact.id
        model_data = dict(
            date=contact.date,
            lead_id=contact.lead.id,
            operator_id=contact.operator.id,
            source_id=contact.source.id,
            processed=contact.processed
        )

        async with self._session.begin():
            source_in_db = await self._session.scalar(select(DBSource).where(DBSource.id == contact.source.id))
            if source_in_db is None:
                raise ValueError(f'Source with id <{contact.source.id}> does not exist')

            lead_in_db = await self._session.scalar(select(DBLead).where(DBLead.id == contact.lead.id))
            if lead_in_db is None:
                raise ValueError(f'Lead with id <{contact.lead.id}> does not exist')

            operator_in_db = await self._session.scalar(select(DBOperator).where(DBOperator.id == contact.operator.id))
            if operator_in_db is None:
                raise ValueError(f'Operator with id <{contact.operator.id}> does not exist')

            operator_load = await self._session.scalar(
                select(func.count()).select_from(
                    select(DBContact)
                    .where(DBContact.operator_id == operator_in_db.id, ~DBContact.processed)
                    .subquery('operator_active_contact')
                )
            )
            if operator_load >= operator_in_db.load_limit:
                raise ValueError(f'Operator with id <{operator_in_db.id}> is too busy')

            await self._session.execute(
                insert(DBContact)
                .values(id=id, **model_data)
                .on_conflict_do_update(
                    index_elements=['id'],
                    set_=model_data
                )
            )

    async def get(self, contact_id: UUID) -> DomainContact:
        contact_from_db = await self._session.scalar(
            select(DBContact).where(DBContact.id == contact_id)
        )
        if contact_from_db is None:
            return

        lead_from_db = await self._session.scalar(
            select(DBLead).where(DBLead.id == contact_from_db.lead_id)
        )
        operator_from_db = await self._session.scalar(
            select(DBOperator).where(DBOperator.id == contact_from_db.operator_id)
        )
        source_from_db = await self._session.scalar(
            select(DBSource).where(DBSource.id == contact_from_db.source_id)
        )

        return DomainContact(
            id=contact_from_db.id,
            date=contact_from_db.date,
            lead=DomainLead(
                id=lead_from_db.id,
                phone=lead_from_db.phone
            ),
            source=DomainSource(
                id=source_from_db.id,
                description=source_from_db.description
            ),
            operator=DomainOperator(
                id=operator_from_db.id,
                description=operator_from_db.description,
                is_active=operator_from_db.is_active,
                load_limit=operator_from_db.load_limit
            ),
            processed=contact_from_db.processed
        )

    async def get_contacts(self, lead_id: UUID, only_active: bool = True) -> list[DomainContact]:
        active_contracts_query = (
            select(DBContact)
            .where(~DBContact.processed, DBContact.lead_id == lead_id)
            .subquery('active_contact')
        ) if only_active else (
            select(DBContact).where(DBContact.lead_id == lead_id).subquery('active_contact')
        )
        DBContact_aliased = aliased(DBContact, active_contracts_query)

        lead_query = select(DBLead).where(DBLead.id == lead_id).subquery('target_lead')
        DBLead_aliased = aliased(DBLead, lead_query)

        query = select(DBLead_aliased, DBContact_aliased, DBSource, DBOperator).select_from(
            lead_query
            .join(active_contracts_query, DBContact_aliased.lead_id == DBLead_aliased.id)
            .join(DBSource, DBContact_aliased.source_id == DBSource.id)
            .join(DBOperator, DBContact_aliased.operator_id == DBOperator.id)
        )

        results = await self._session.execute(query)
        contacts = []
        for lead, contact, source, operator in results.all():
            contacts.append(
                DomainContact(
                    id=contact.id,
                    date=contact.date,
                    lead=DomainLead(
                        id=lead.id,
                        phone=lead.phone
                    ),
                    source=DomainSource(
                        id=source.id,
                        description=source.description
                    ),
                    operator=DomainOperator(
                        id=operator.id,
                        description=operator.description,
                        is_active=operator.is_active,
                        load_limit=operator.load_limit
                    ),
                    processed=contact.processed
                )
            )
        return contacts

    async def delete(self, contact_id: UUID) -> None:
        async with self._session.begin():
            await self._session.execute(
                delete(DBContact).where(DBContact.id == contact_id)
            )
