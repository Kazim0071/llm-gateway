import uuid
from fastapi import Request

async def request_logging_middleware(request: Request, call_next):

    request_id = uuid.uuid4()
    response = await call_next(request)

    response.headers["X-Request-ID"] = str(request_id)

    return response
