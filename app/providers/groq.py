from collections.abc import Iterator
from groq import Groq
from app.config import settings
from app.providers.base import BaseLLMProvider

client = Groq(
    api_key=settings.groq_api_key,
    timeout=settings.llm_timeout_ms / 1000
)

class GroqProvider(BaseLLMProvider):
    def __init__(self, model_name: str = settings.groq_model):
        self.model_name = model_name

    def name(self)-> str:
        return self.model_name

    def generate(self, prompt: str)-> str:

        response = client.chat.completions.create(
            model=self.model_name,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.choices[0].message.content

    def generate_stream(self, prompt: str)-> Iterator[str]:

        response = client.chat.completions.create(
            model=self.model_name,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            stream=True
        )

        for chunk in response:
            content = chunk.choices[0].delta.content
            if content:
                yield content