from collections.abc import Iterator
from google import genai
from google.genai import types
from app.config import settings
from app.providers.base import BaseLLMProvider

client = genai.Client(
    api_key=settings.gemini_api_key,
    http_options=types.HttpOptions(
        timeout=settings.llm_timeout_ms
    )
)


class GeminiProvider(BaseLLMProvider):

    def __init__(self, model_name: str = settings.gemini_model):
        self.model_name = model_name

    def name(self)-> str:
        return self.model_name

    def generate(self, prompt:str)-> str:
        response = client.models.generate_content(
            model=self.model_name,
            contents=prompt
        )

        return response.text

    def generate_stream(self, prompt: str)-> Iterator[str]:
        response = client.models.generate_content_stream(
            model=self.model_name,
            contents=prompt
        )

        for chunk in response:
            if chunk.text:
                yield chunk.text