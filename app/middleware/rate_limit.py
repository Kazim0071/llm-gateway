import time
import math
from collections import defaultdict
from fastapi import Request
from fastapi.responses import JSONResponse

max_limit = 5
time_limit = 60

client_req_and_time = defaultdict(list)

async def rate_limit_middleware(request: Request, call_next):

    client_ip = request.client.host if request.client and request.client.host else "unknown"
    now = time.time()

    client_req_and_time[client_ip] = [t for t in client_req_and_time[client_ip] if now - t < time_limit]
    
    if len(client_req_and_time[client_ip]) >= max_limit:
            old_req = client_req_and_time[client_ip][0]
            retry_after = max(1, math.ceil((old_req + time_limit) - now))

            return JSONResponse(
                status_code=429,
                content={
                    "error": "Too many requests",
                    "retry_after_seconds": retry_after
                },
                headers={"Retry-After": str(retry_after)}
            )

    client_req_and_time[client_ip].append(now)
    response = await call_next(request)
    response.headers["X-RateLimit-Remaining"] = str(max_limit - len(client_req_and_time[client_ip]))

    return response