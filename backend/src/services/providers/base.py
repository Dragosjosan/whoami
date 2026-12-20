from abc import ABC, abstractmethod

from schemas.decision import DecisionRequest, DecisionResponse


class DecisionProviderError(RuntimeError):
    pass


class DecisionModelProvider(ABC):
    @property
    @abstractmethod
    def model_name(self) -> str:
        pass

    @abstractmethod
    def evaluate_questions(self, request: DecisionRequest) -> DecisionResponse:
        pass
