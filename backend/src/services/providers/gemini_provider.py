from google import genai
from google.genai import decisions as genai_decisions
from google.genai.errors import APIError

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


class GeminiDecisionProvider(DecisionModelProvider):
    def __init__(self, model: str, api_key: str) -> None:
        self._model = model
        self._client = genai.Client(
            api_key=api_key,
            http_options={"api_version": "v1beta"},
        )

    @property
    def model_name(self) -> str:
        return self._model

    def evaluate_questions(self, request: DecisionRequest) -> DecisionResponse:
        sdk_questions: dict[str, genai_decisions.Question] = {}
        for key, question in request.questions.items():
            if isinstance(question, NoulQuestion):
                noul_criteria = (
                    genai_decisions.NoulCriteria(
                        true_description=question.criteria.true_description,
                        false_description=question.criteria.false_description,
                    )
                    if question.criteria is not None
                    else None
                )
                sdk_questions[key] = genai_decisions.NoulQuestion(
                    instructions=question.instructions,
                    criteria=noul_criteria,
                )
            elif isinstance(question, ChoiceQuestion):
                sdk_questions[key] = genai_decisions.ChoiceQuestion(
                    instructions=question.instructions,
                    criteria=question.criteria,
                )
            elif isinstance(question, ScoreQuestion):
                sdk_questions[key] = genai_decisions.ScoreQuestion(
                    instructions=question.instructions,
                    criteria=question.criteria,
                )

        try:
            raw_response = self._client.decisions.create(
                model=self._model,
                input=request.input_text,
                questions=sdk_questions,
            )
        except APIError as error:
            raise DecisionProviderError(f"Gemini decision request failed: {error}") from error

        nouls: dict[str, NoulAnswer] = {}
        choices: dict[str, ChoiceAnswer] = {}
        scores: dict[str, ScoreAnswer] = {}

        answers = raw_response.answers or {}
        for key, answer in answers.items():
            if isinstance(answer, genai_decisions.NoulAnswer):
                nouls[key] = NoulAnswer(probability=answer.noul)
            elif isinstance(answer, genai_decisions.ChoiceAnswer):
                choices[key] = ChoiceAnswer(
                    choice=answer.choice,
                    probabilities=dict(answer.probabilities),
                )
            elif isinstance(answer, genai_decisions.ScoreAnswer):
                scores[key] = ScoreAnswer(
                    score=answer.score,
                    probabilities={
                        int(level): prob for level, prob in answer.probabilities.items()
                    },
                )

        input_tokens = (
            raw_response.usage.total_input_tokens or 0 if raw_response.usage is not None else 0
        )
        return DecisionResponse(
            nouls=nouls,
            choices=choices,
            scores=scores,
            input_tokens=input_tokens,
        )
