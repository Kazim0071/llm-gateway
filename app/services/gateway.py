from collections.abc import Iterator
import time
import httpx
import logging
from app.providers.base import BaseLLMProvider
from app.providers.gemini import GeminiProvider
from app.providers.groq import GroqProvider
from app.services.cache import get_from_cache, save_to_cache

logger = logging.getLogger(__name__)
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}

def is_retryable_error(exc: Exception)-> bool:

    code = getattr(exc, "code", None) or getattr(exc, "status_code", None)

    if code in RETRYABLE_STATUS_CODES:
        return True

    return isinstance(exc, (TimeoutError, ConnectionError, httpx.TransportError))

def ask_with_retry(prompt: str, providers: list[BaseLLMProvider], max_attempts=3):
    
    for attempt in range(max_attempts):
        try:
            return providers.generate(prompt)
        except Exception as exc:
            if not is_retryable_error(exc) or attempt == max_attempts - 1:
                raise

            delay = 2**attempt

            logger.warning(
                f"LLM call attempt failed {attempt + 1} / {max_attempts}"
                f"rety in {delay}s. Error{exc}"
            )
            time.sleep(delay)

def ask_with_fallback(prompt: str, providers: list[BaseLLMProvider] | None = None)-> tuple[str, str]:
    if providers is None:
        providers = [GeminiProvider(), GroqProvider()]

    cache = get_from_cache(prompt)
    if cache is not None:
        return cache

    for provider in providers:
        try:
            answer = ask_with_retry(prompt, provider)
            save_to_cache(prompt, answer, provider.name())
            return answer, provider.name()
        except Exception as exc:
            last_error = exc
            logger.warning(f"{provider.name()} failed, trying next...")

    raise last_error

def ask_stream_with_fallback(prompt: str, providers: list[BaseLLMProvider] | None = None)-> Iterator[str]:
    if providers is None:
        providers = [GeminiProvider(), GroqProvider()]

    last_error: Exception | None = None

    
    for provider in providers:
        yield_any = False
        try:
            for piece in provider.generate_stream(prompt):
                yield_any = True
                yield piece
            return 

        except Exception as exc:
            if yield_any:
                raise 
    
            last_error = exc
            logger.warning(f"{provider.name()} stream failed, trying next...")
                
    if last_error is not None:
        raise last_error
    raise RuntimeError("No providers available")