import logging
from fastapi import APIRouter, HTTPException, Request
from app.config import settings
from app.schemas import AskRequest, AskResponse
from app.services.gateway import ask_with_retry

router = APIRouter()
logger = logging.getLogger("gateway")

@router.get("/health")
def check_health():
    return {"status": "ok"}

@router.post("/ask", response_model = AskResponse)
def ask_llm(request: AskRequest, http_request: Request):

    http_request.state.model = settings.gemini_model

    try:
        model_answer = ask_with_retry(request.prompt)

        if model_answer is None:
            raise ValueError("Empty response from Gemini")

        return {
            "answer": model_answer,
            "model": settings.gemini_model
        }
    except Exception as e:
        request_id = getattr(http_request.state, "request_id", "unknown")
        logger.error("request_id=%s error=%s", request_id, str(e))
        raise HTTPException(status_code=502, detail="Failed to get response from LLM provider.")
