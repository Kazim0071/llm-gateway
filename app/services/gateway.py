import time
import httpx
import logging
from app.providers.gemini import ask_gemini

logger = logging.getLogger(__name__)
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}

def is_retryable_error(exc: Exception)-> bool:

    code = getattr(exc, "code", None) or getattr(exc, "status_code", None)

    if code in RETRYABLE_STATUS_CODES:
        return True

    return isinstance(exc, (TimeoutError, ConnectionError, httpx.TransportError))

def ask_with_retry(request: str, max_attempts=3):
    
    for attempt in range(max_attempts):
        try:
            return ask_gemini(request)
        except Exception as exc:
            if not is_retryable_error(exc) or attempt == max_attempts - 1:
                raise

            delay = 2**attempt

            logger.warning(
                f"LLM call attempt failed {attempt + 1} / {max_attempts}"
                f"rety in {delay}s. Error{exc}"
            )
            time.sleep(delay)