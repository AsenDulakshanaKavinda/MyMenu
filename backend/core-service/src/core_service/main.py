import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from core_service.common.config import get_settings
from core_service.database.connection import Database
from core_service.modules.orders.router import order_router
from core_service.modules.restaurant.router import restaurants_router
from core_service.modules.tables.router import table_router
from core_service.modules.menu.router import menu_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    db_url = settings.settings.database_url_async
    if db_url is None:
        db_url = os.getenv("DATABASE_URL_ASYNC")
    db = await Database.get_instance(db_url=db_url)

    app.state.db = db
    app.state.settings = settings

    yield

    await Database.disconnect()


app = FastAPI(lifespan=lifespan)


@app.get("/")
async def root(request: Request):
    return {
        "message": f"This is the {request.app.state.settings.config.name}, version: {request.app.state.settings.config.version}"
    }


app.include_router(router=order_router, prefix="/api/v1")
app.include_router(router=restaurants_router, prefix="/api/v1")
app.include_router(router=table_router, prefix="/api/v1")
app.include_router(router=menu_router, prefix="/api/v1")
