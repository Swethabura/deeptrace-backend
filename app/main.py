import logging

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.research_sessions import router as research_session_router
from app.api.research_tasks import router as research_tasks_router
from app.api.research_workflows import router as research_workflow_router
from app.core.config import get_settings
from app.core.database import get_db
from app.core.exception_handlers import app_error_handler, unexpected_error_handler
from app.core.exceptions import AppError
from app.core.logging import setup_logging
from app.core.middleware import request_logging_middleware
from app.core.responses import success_response

settings = get_settings()

setup_logging()

logger = logging.getLogger(__name__)

app = FastAPI(
    title="DEEPTRACE API",
    description="Autonomous Research Lab",
    version="0.1.0",
    debug=settings.DEBUG
)

app.add_exception_handler(AppError, app_error_handler),
app.add_exception_handler(Exception, unexpected_error_handler)

app.middleware("http")(request_logging_middleware)

@app.get("/health")
def health_route():
    logger.info("Health check requested")
    
    return success_response(
        message="DEEPTRACE API is running",
        data={
            "status": "healthy",
            "environment": settings.APP_ENV,
        },
    )

@app.get("/test-error")
async def test_error():
    raise AppError(
        message="Test resource not found",
        status_code=404,
        error_code="TEST_NOT_FOUND"
    )
    
@app.get("/test-db")
async def test_db(
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(text('SELECT 1'))
    
    return success_response(
        message="Database connection successful",
        data={
            "result": result.scalar_one()
        }
    )
    
app.include_router(research_session_router)
app.include_router(research_tasks_router)
app.include_router(research_workflow_router)