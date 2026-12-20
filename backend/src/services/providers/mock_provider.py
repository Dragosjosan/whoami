from typing import NamedTuple

from schemas.decision import (
    ChoiceAnswer,
    DecisionRequest,
    DecisionResponse,
    NoulAnswer,
    ScoreAnswer,
)
from services.providers.base import DecisionModelProvider


class MockNameProfile(NamedTuple):
    is_real_name: float
    token_given_probabilities: tuple[float, ...]
    given_first_probability: float
    origins: dict[str, float]
    male_probability: float
    commonality_score: float
    decades: tuple[float, ...]


MOCK_PROFILES: dict[str, MockNameProfile] = {
    "kovács jános": MockNameProfile(
        is_real_name=0.99,
        token_given_probabilities=(0.02, 0.96),
        given_first_probability=0.05,
        origins={"HU": 0.94, "SK": 0.04, "RO": 0.02},
        male_probability=0.99,
        commonality_score=3.0,
        decades=(0.11, 0.18, 0.25, 0.22, 0.13, 0.06, 0.03, 0.02),
    ),
    "dragoș josan": MockNameProfile(
        is_real_name=0.99,
        token_given_probabilities=(0.99, 0.03),
        given_first_probability=0.98,
        origins={"RO": 0.74, "MD": 0.19, "IT": 0.04, "DE": 0.02},
        male_probability=0.99,
        commonality_score=1.0,
        decades=(0.03, 0.07, 0.15, 0.29, 0.27, 0.12, 0.05, 0.02),
    ),
    "alex taylor": MockNameProfile(
        is_real_name=0.99,
        token_given_probabilities=(0.58, 0.39),
        given_first_probability=0.75,
        origins={"GB": 0.44, "US": 0.41, "DE": 0.06},
        male_probability=0.53,
        commonality_score=3.0,
        decades=(0.04, 0.06, 0.11, 0.20, 0.29, 0.19, 0.08, 0.03),
    ),
    "jean-luc van der berg": MockNameProfile(
        is_real_name=0.99,
        token_given_probabilities=(0.99, 0.02, 0.02, 0.03),
        given_first_probability=0.99,
        origins={"BE": 0.48, "NL": 0.36, "FR": 0.13},
        male_probability=0.99,
        commonality_score=2.0,
        decades=(0.12, 0.26, 0.28, 0.17, 0.10, 0.04, 0.02, 0.01),
    ),
    "kowalski": MockNameProfile(
        is_real_name=0.98,
        token_given_probabilities=(0.03,),
        given_first_probability=0.50,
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


class MockDecisionProvider(DecisionModelProvider):
    def __init__(self, model: str = "mock-decision-1") -> None:
        self._model = model

    @property
    def model_name(self) -> str:
        return self._model

    def evaluate_questions(self, request: DecisionRequest) -> DecisionResponse:
        key = request.input_text.strip().lower()
        if key in NON_NAME_WORDS:
            return DecisionResponse(nouls={"is_real_name": NoulAnswer(probability=0.03)})

        profile = MOCK_PROFILES.get(key)
        tokens = request.input_text.split(" ")

        if profile is None:
            token_given = tuple(0.91 if index == 0 else 0.07 for index in range(len(tokens)))
            profile = MockNameProfile(
                is_real_name=0.95,
                token_given_probabilities=token_given,
                given_first_probability=0.92,
                origins={"DE": 0.42, "FR": 0.26, "GB": 0.19, "US": 0.10},
                male_probability=0.14,
                commonality_score=2.0,
                decades=(0.04, 0.09, 0.14, 0.21, 0.28, 0.15, 0.06, 0.03),
            )

        choices: dict[str, ChoiceAnswer] = {}
        for index, given_prob in enumerate(profile.token_given_probabilities):
            family_prob = round(1.0 - given_prob, 4)
            winner = "given_name" if given_prob >= family_prob else "family_name"
            choices[f"token_{index}_role"] = ChoiceAnswer(
                choice=winner,
                probabilities={"given_name": given_prob, "family_name": family_prob},
            )

        if "name_order" in request.questions:
            given_first = profile.given_first_probability
            family_first = round(1.0 - given_first, 4)
            choices["name_order"] = ChoiceAnswer(
                choice="given_first" if given_first >= family_first else "family_first",
                probabilities={"given_first": given_first, "family_first": family_first},
            )

        top_country = max(profile.origins, key=lambda code: profile.origins[code])
        choices["country_of_origin"] = ChoiceAnswer(
            choice=top_country,
            probabilities=dict(profile.origins),
        )

        female_probability = round(1.0 - profile.male_probability, 4)
        choices["sex"] = ChoiceAnswer(
            choice="male" if profile.male_probability >= female_probability else "female",
            probabilities={"male": profile.male_probability, "female": female_probability},
        )

        decade_probs = {index: prob for index, prob in enumerate(profile.decades)}
        expected_decade = sum(index * prob for index, prob in decade_probs.items())

        return DecisionResponse(
            nouls={"is_real_name": NoulAnswer(probability=profile.is_real_name)},
            choices=choices,
            scores={
                "birth_decade": ScoreAnswer(
                    score=expected_decade,
                    probabilities=decade_probs,
                ),
                "commonality": ScoreAnswer(score=profile.commonality_score),
            },
        )
