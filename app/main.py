from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import router as api_router
from app.containers import Container


@asynccontextmanager
async def lifespan(app: FastAPI):
    container = Container()
    container.init_resources()

    async with container.db_engine().begin() as conn:
        await conn.run_sync(container.metadata().create_all)
    yield

    container.shutdown_resources()


app = FastAPI(lifespan=lifespan)
app.include_router(api_router)
