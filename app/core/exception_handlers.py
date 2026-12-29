import logging

from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.exceptions import AppError

logger = logging.getLogger(__name__)


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:

    logger.warning(
        "Application error | path=%s | code=%s", request.url.path, exc.error_code
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "message": exc.message, "errorCode": exc.error_code},
    )


async def unexpected_error_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.warning("Unexpected error | path=%s", request.url.path)

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "An unexpected error occurred",
            "errorCode": "INTERNAL_SERVER_ERROR",
        },
    )
