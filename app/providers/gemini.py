from google import genai
from app.config import settings

client = genai.Client(api_key=settings.gemini_api_key)

def ask_gemini(prompt: str)-> str:
    """Take the respose from the user then call the model and return the response."""

    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=prompt
    )
    
    return response.text