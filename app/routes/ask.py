from fastapi.responses import StreamingResponse
import logging
from fastapi import APIRouter, HTTPException, Request
from app.config import settings
from app.schemas import AskRequest, AskResponse
from app.services.gateway import ask_with_fallback, ask_stream_with_fallback

router = APIRouter()
logger = logging.getLogger("gateway")

@router.get("/health")
def check_health():
    return {"status": "ok"}

@router.post("/ask", response_model = AskResponse)
def ask_llm(request: AskRequest, http_request: Request):

    try:
        model_answer, model_used = ask_with_fallback(request.prompt)
        http_request.state.model = model_used

        if model_answer is None:
            raise ValueError("Empty response from Gemini")

        return {
            "answer": model_answer,
            "model": model_used
        }
    except Exception as e:
        request_id = getattr(http_request.state, "request_id", "unknown")
        logger.error("request_id=%s error=%s", request_id, str(e))
        raise HTTPException(status_code=502, detail="Failed to get response from LLM provider.")

@router.post("/ask/stream")
def ask_ll_stram(request: AskRequest):
    
    def event_generator():
        for piece in ask_stream_with_fallback(request.prompt):
            yield f"data: {piece}\n\n"
        yield f"data: [DONE]\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream"
    )