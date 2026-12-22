from abc import ABC, abstractmethod

class BaseLLMProvider(ABC):
    @abstractmethod
    def name(self)-> str:
        pass

    @abstractmethod
    def generate(self, prompt: str)-> str:
        pass