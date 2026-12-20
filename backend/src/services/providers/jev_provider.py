from typesafe_sdk import (
    Choice,
    Noul,
    Score,
    TypeSafeClient,
    TypeSafeError,
)
from typesafe_sdk import ChoiceAnswer as TypeSafeChoiceAnswer
from typesafe_sdk import NoulAnswer as TypeSafeNoulAnswer
from typesafe_sdk import NoulCriteria as TypeSafeNoulCriteria
from typesafe_sdk import ScoreAnswer as TypeSafeScoreAnswer

from schemas.decision import (
    ChoiceAnswer,
    ChoiceQuestion,
    DecisionRequest,
    DecisionResponse,
    NoulAnswer,
    NoulQuestion,
    ScoreAnswer,
    ScoreQuestion,
)
from services.providers.base import DecisionModelProvider, DecisionProviderError


class JevDecisionProvider(DecisionModelProvider):
    def __init__(
        self,
        model: str,
        api_key: str,
        base_url: str = "https://api.typesafe.ai",
    ) -> None:
        self._model = model
        self._client = TypeSafeClient(
            api_key=api_key,
            model=model,
            base_url=base_url,
        )

    @property
    def model_name(self) -> str:
        return self._model

    def evaluate_questions(self, request: DecisionRequest) -> DecisionResponse:
        sdk_questions: dict[str, Noul | Choice | Score] = {}
        for key, question in request.questions.items():
            if isinstance(question, NoulQuestion):
                noul_criteria: TypeSafeNoulCriteria | None = None
                if question.criteria is not None:
                    noul_criteria = {
                        "true": question.criteria.true_description,
                        "false": question.criteria.false_description,
                    }
                sdk_questions[key] = Noul(
                    instructions=question.instructions,
                    criteria=noul_criteria,
                )
            elif isinstance(question, ChoiceQuestion):
                sdk_questions[key] = Choice(
                    instructions=question.instructions,
                    criteria=question.criteria,
                )
            elif isinstance(question, ScoreQuestion):
                sdk_questions[key] = Score(
                    instructions=question.instructions,
                    criteria=question.criteria,
                )

        try:
            raw_response = self._client.system_one(
                state=request.input_text,
                questions=sdk_questions,
                model=self._model,
            )
        except TypeSafeError as error:
            raise DecisionProviderError(f"Jev decision request failed: {error}") from error

        nouls: dict[str, NoulAnswer] = {}
        choices: dict[str, ChoiceAnswer] = {}
        scores: dict[str, ScoreAnswer] = {}

        for key, answer in raw_response.answers.items():
            if isinstance(answer, TypeSafeNoulAnswer):
                nouls[key] = NoulAnswer(probability=answer.noul)
            elif isinstance(answer, TypeSafeChoiceAnswer):
                choices[key] = ChoiceAnswer(
                    choice=answer.choice,
                    probabilities=dict(answer.probabilities),
                )
            elif isinstance(answer, TypeSafeScoreAnswer):
                scores[key] = ScoreAnswer(
                    score=answer.score,
                    probabilities={
                        int(level): prob for level, prob in answer.probabilities.items()
                    },
                )

        input_tokens = raw_response.usage.input_tokens or 0
        return DecisionResponse(
            nouls=nouls,
            choices=choices,
            scores=scores,
            input_tokens=input_tokens,
        )
