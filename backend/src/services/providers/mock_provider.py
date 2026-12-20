import re
from typing import NamedTuple

from schemas.decision import (
    ChoiceAnswer,
    ChoiceQuestion,
    DecisionRequest,
    DecisionResponse,
    NoulAnswer,
    ScoreAnswer,
)
from services.providers.base import DecisionModelProvider

# Extracts the raw name quoted inside the is_real_name question instruction.
QUOTED_NAME_PATTERN = re.compile(r"'([^']+)'")


class MockNameProfile(NamedTuple):
    is_real_name: float
    single_token_given_probability: float
    preferred_split: str | None
    split_probability: float
    origins: dict[str, float]
    male_probability: float
    commonality_score: float
    decades: tuple[float, ...]


MOCK_PROFILES: dict[str, MockNameProfile] = {
    "kovács jános": MockNameProfile(
        is_real_name=0.99,
        single_token_given_probability=0.5,
        preferred_split="family_first_1",
        split_probability=0.98,
        origins={"HU": 0.94, "SK": 0.04, "RO": 0.02},
        male_probability=0.99,
        commonality_score=3.0,
        decades=(0.11, 0.18, 0.25, 0.22, 0.13, 0.06, 0.03, 0.02),
    ),
    "iacob diana": MockNameProfile(
        is_real_name=0.95,
        single_token_given_probability=0.5,
        preferred_split="family_first_1",
        split_probability=0.91,
        origins={"RO": 0.96, "MD": 0.03, "IT": 0.01},
        male_probability=0.01,
        commonality_score=2.0,
        decades=(0.05, 0.22, 0.21, 0.20, 0.18, 0.09, 0.04, 0.01),
    ),
    "dragoș josan": MockNameProfile(
        is_real_name=0.99,
        single_token_given_probability=0.5,
        preferred_split="given_first_1",
        split_probability=0.97,
        origins={"RO": 0.74, "MD": 0.19, "IT": 0.04, "DE": 0.02},
        male_probability=0.99,
        commonality_score=1.0,
        decades=(0.03, 0.07, 0.15, 0.29, 0.27, 0.12, 0.05, 0.02),
    ),
    "dragos josan": MockNameProfile(
        is_real_name=0.99,
        single_token_given_probability=0.5,
        preferred_split="given_first_1",
        split_probability=0.97,
        origins={"RO": 0.74, "MD": 0.19, "IT": 0.04, "DE": 0.02},
        male_probability=0.99,
        commonality_score=1.0,
        decades=(0.03, 0.07, 0.15, 0.29, 0.27, 0.12, 0.05, 0.02),
    ),
    "alex taylor": MockNameProfile(
        is_real_name=0.99,
        single_token_given_probability=0.5,
        preferred_split="given_first_1",
        split_probability=0.61,
        origins={"GB": 0.44, "US": 0.41, "DE": 0.06},
        male_probability=0.53,
        commonality_score=3.0,
        decades=(0.04, 0.06, 0.11, 0.20, 0.29, 0.19, 0.08, 0.03),
    ),
    "jean-luc van der berg": MockNameProfile(
        is_real_name=0.99,
        single_token_given_probability=0.5,
        preferred_split="given_first_1",
        split_probability=0.99,
        origins={"BE": 0.48, "NL": 0.36, "FR": 0.13},
        male_probability=0.99,
        commonality_score=2.0,
        decades=(0.12, 0.26, 0.28, 0.17, 0.10, 0.04, 0.02, 0.01),
    ),
    "kowalski": MockNameProfile(
        is_real_name=0.98,
        single_token_given_probability=0.03,
        preferred_split=None,
        split_probability=0.97,
        origins={"PL": 0.86, "DE": 0.07, "US": 0.05},
        male_probability=0.50,
        commonality_score=3.0,
        decades=(0.12, 0.13, 0.13, 0.13, 0.13, 0.12, 0.12, 0.12),
    ),
}

NON_NAME_WORDS: frozenset[str] = frozenset(
    {
        "laptop",
        "table",
        "chair",
        "phone",
        "asdf",
        "test",
        "hello",
        "car",
        "coffee",
        "keyboard",
    }
)


def extract_lookup_key(request: DecisionRequest) -> str:
    is_name_question = request.questions.get("is_real_name")
    if is_name_question is not None:
        match = QUOTED_NAME_PATTERN.search(is_name_question.instructions)
        if match:
            return match.group(1).strip().lower()
    return request.input_text.strip().lower()


class MockDecisionProvider(DecisionModelProvider):
    def __init__(self, model: str = "mock-decision-1") -> None:
        self._model = model

    @property
    def model_name(self) -> str:
        return self._model

    def evaluate_questions(self, request: DecisionRequest) -> DecisionResponse:
        key = extract_lookup_key(request)
        if key in NON_NAME_WORDS:
            return DecisionResponse(nouls={"is_real_name": NoulAnswer(probability=0.03)})

        profile = MOCK_PROFILES.get(key)
        token_count = sum(1 for q_key in request.questions if q_key.endswith("_sex"))

        if profile is None:
            profile = MockNameProfile(
                is_real_name=0.95,
                single_token_given_probability=0.88,
                preferred_split="given_first_1" if token_count >= 2 else None,
                split_probability=0.91,
                origins={"DE": 0.42, "FR": 0.26, "GB": 0.19, "US": 0.10},
                male_probability=0.14,
                commonality_score=2.0,
                decades=(0.04, 0.09, 0.14, 0.21, 0.28, 0.15, 0.06, 0.03),
            )

        choices: dict[str, ChoiceAnswer] = {}
        scores: dict[str, ScoreAnswer] = {
            "commonality": ScoreAnswer(score=profile.commonality_score),
        }

        if "token_0_role" in request.questions:
            given_prob = profile.single_token_given_probability
            family_prob = round(1.0 - given_prob, 4)
            choices["token_0_role"] = ChoiceAnswer(
                choice="given_name" if given_prob >= family_prob else "family_name",
                probabilities={"given_name": given_prob, "family_name": family_prob},
            )

        split_question = request.questions.get("best_first_last")
        if isinstance(split_question, ChoiceQuestion) and profile.preferred_split is not None:
            split_keys = list(split_question.criteria.keys())
            remaining = max(0.0, 1.0 - profile.split_probability)
            other_count = max(1, len(split_keys) - 1)
            choices["best_first_last"] = ChoiceAnswer(
                choice=profile.preferred_split,
                probabilities={
                    split_key: (
                        profile.split_probability
                        if split_key == profile.preferred_split
                        else remaining / other_count
                    )
                    for split_key in split_keys
                },
            )

        female_probability = round(1.0 - profile.male_probability, 4)
        decade_probs = {index: prob for index, prob in enumerate(profile.decades)}
        expected_decade = sum(index * prob for index, prob in decade_probs.items())

        for index in range(token_count):
            choices[f"token_{index}_sex"] = ChoiceAnswer(
                choice="male" if profile.male_probability >= female_probability else "female",
                probabilities={"male": profile.male_probability, "female": female_probability},
            )
            scores[f"token_{index}_birth_decade"] = ScoreAnswer(
                score=expected_decade,
                probabilities=decade_probs,
            )

        top_country = max(profile.origins, key=lambda code: profile.origins[code])
        choices["country_of_origin"] = ChoiceAnswer(
            choice=top_country,
            probabilities=dict(profile.origins),
        )

        return DecisionResponse(
            nouls={"is_real_name": NoulAnswer(probability=profile.is_real_name)},
            choices=choices,
            scores=scores,
        )
