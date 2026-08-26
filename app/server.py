from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api.routes import router
from app.core.config import get_settings
import logging
from app.agent.service import AgentService

async def startup(app: FastAPI):
    settings = get_settings()
    app.state.settings = settings

    logger = logging.getLogger(__name__)
    app.state.logger = logger

    agent_service = AgentService(settings)
    app.state.agent_service = agent_service

    # Watcher
    watch_result = app.state.agent_service.start_gmail_watch()
    logger.info(
        "Gmail watch started: %s",
        watch_result
    )


async def shutdown(app: FastAPI):
    pass

@asynccontextmanager
async def lifespan(app: FastAPI):
    await startup(app)

    try:
        yield
    finally:
        await shutdown(app)

app = FastAPI(
    title="Email Agent",
    lifespan=lifespan
)

app.include_router(router)