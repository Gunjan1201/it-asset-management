
import logging
import time

from fastapi import Request

logger = logging.getLogger(__name__)


async def request_logging_middleware(
    request: Request,
    call_next,
):
    """Log incoming requests and their processing times."""

    start_time = time.perf_counter()

    try:
        response = await call_next(request)
    except Exception:
        process_time = (time.perf_counter() - start_time) * 1000

        logger.exception(
            "%s %s failed after %.2f ms",
            request.method,
            request.url.path,
            process_time,
        )
        raise

    process_time = (time.perf_counter() - start_time) * 1000

    logger.info(
        "%s %s | Status: %s | Duration: %.2f ms",
        request.method,
        request.url.path,
        response.status_code,
        process_time,
    )

    response.headers["X-Process-Time"] = f"{process_time:.2f}"

    return response
