from fastapi import FastAPI
from app.routes.ask import router
from app.middleware.logging import request_logging_middleware
from app.middleware.rate_limit import rate_limit_middleware

app = FastAPI()

app.include_router(router)
app.middleware("http")(rate_limit_middleware)
app.middleware("http")(request_logging_middleware)