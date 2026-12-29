import logging
import time
import uuid

from fastapi import Request

logger = logging.getLogger(__name__)


async def request_logging_middleware(request: Request, call_next):
    request_id = str(uuid.uuid4())
    start_time = time.perf_counter()

    request.state.request_id = request_id

    try:
        response = await call_next(request)
    except Exception:
        duration = time.perf_counter() - start_time

        logger.exception(
            "Request failed | request_id=%s | method=%s | path=%s | duration=%.4fs",
            request_id,
            request.method,
            request.url.path,
            duration,
        )

        raise

    duration = time.perf_counter() - start_time

    response.headers["X-Request-ID"] = request_id

    logger.info(
        "Requested completed | request_id=%s | method=%s | path=%s | duration=%.4fs",
        request_id,
        request.method,
        request.url.path,
        duration,
    )

    return response
