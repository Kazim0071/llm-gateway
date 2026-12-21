import uuid
import logging
import time
from fastapi import Request

logging.basicConfig(
    level = logging.INFO,
    format = "%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger("gateway")

async def request_logging_middleware(request: Request, call_next):

    request_id = str(uuid.uuid4())

    request.state.request_id = request_id
    request.state.model = None

    start = time.perf_counter()
    response = await call_next(request)
    end = time.perf_counter()

    latency_ms = round((end - start) * 1000, 2)
    response.headers["X-Request-ID"] = str(request_id)

    logger.info({
        "request_id": request_id,
        "request_method": request.method,
        "request_url_path": request.url.path,
        "response_status_code": response.status_code,
        "latency_ms": latency_ms,
        "model": request.state.model
    })
    return response

