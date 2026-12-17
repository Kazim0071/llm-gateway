from fastapi import APIRouter, HTTPException
from app.config import settings
from app.schemas import AskRequest, AskResponse
from app.providers.gemini import ask_gemini

router = APIRouter()

@router.get("/health")
def check_health():
    return {"status": "ok"}

@router.post("/ask", response_model = AskResponse)
def ask_llm(request: AskRequest):
    try:
        model_answer = ask_gemini(request.prompt)

        if model_answer is None:
            raise ValueError("Empty response from Gemini")

        return {
            "answer": model_answer,
            "model": settings.gemini_model
        }
    except Exception:
        raise HTTPException(status_code=502, detail="Failed to get response from LLM provider.")
