from collections.abc import Iterator
from abc import ABC, abstractmethod

class BaseLLMProvider(ABC):
    @abstractmethod
    def name(self)-> str:
        pass

    @abstractmethod
    def generate(self, prompt: str)-> str:
        pass

    @abstractmethod
    def generate_stream(self, prompt: str)-> Iterator[str]:
        pass