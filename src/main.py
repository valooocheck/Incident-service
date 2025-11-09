from collections.abc import AsyncGenerator, Callable
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.responses import ORJSONResponse

import db
from api import router
from core.config import config
from core.logger import logger


def get_lifespan() -> Callable:
    """Возвращает lifespan-функцию для FastAPI."""

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
        db.db_manager.init(config.db.dsn)
        yield
        if db.db_manager.is_initialized():
            logger.info("Закрытие пула соединений базы данных...")
            await db.db_manager.close()
            logger.info("Пул соединений базы данных закрыт.")

    return lifespan


openapi_params = (
    {"docs_url": "/docs", "openapi_url": "/api/openapi.json"}
    if config.app.debug
    else {"docs_url": None, "openapi_url": None}
)
app = FastAPI(title="Incidents API", lifespan=get_lifespan(), default_response_class=ORJSONResponse, **openapi_params)

app.include_router(router)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
