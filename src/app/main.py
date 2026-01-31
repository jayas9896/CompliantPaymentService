from fastapi import FastAPI
from src.app.core.config import settings

def create_application() -> FastAPI:
    application = FastAPI(
        title=settings.PROJECT_NAME,
        openapi_url=f"{settings.API_V1_STR}/openapi.json",
        docs_url=f"{settings.API_V1_STR}/docs",
    )

    # Include routers
    from src.app.api.api import api_router
    application.include_router(api_router, prefix=settings.API_V1_STR)
    
    from src.app.db.session import engine
    from src.app.db.base_class import Base
    # Make sure all models are imported so Base knows them
    from src.app import models # noqa

    @application.on_event("startup")
    async def startup():
        # Dev only: Create tables
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    @application.get("/health")
    async def health_check():
        return {"status": "ok", "service": "Unified Payment Service"}

    return application

app = create_application()
