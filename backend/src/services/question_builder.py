from typing import Literal, NamedTuple

from data.countries import COUNTRY_CHOICE_CRITERIA
from schemas.decision import (
    ChoiceQuestion,
    DecisionQuestion,
    DecisionRequest,
    NoulCriteria,
    NoulQuestion,
    ScoreQuestion,
)
from schemas.name_input import ValidatedName

DECADE_OPTIONS: tuple[str, ...] = (
    "1950s",
    "1960s",
    "1970s",
    "1980s",
    "1990s",
    "2000s",
    "2010s",
    "2020s",
)

DECADE_RUBRIC: tuple[str, ...] = (
    "1950s: given name most typical for people born between 1950 and 1959.",
    "1960s: given name most typical for people born between 1960 and 1969.",
    "1970s: given name most typical for people born between 1970 and 1979.",
    "1980s: given name most typical for people born between 1980 and 1989.",
    "1990s: given name most typical for people born between 1990 and 1999.",
    "2000s: given name most typical for people born between 2000 and 2009.",
    "2010s: given name most typical for people born between 2010 and 2019.",
    "2020s: given name most typical for people born between 2020 and 2029.",
)

COMMONALITY_LABELS: tuple[str, ...] = (
    "Rare",
    "Uncommon",
    "Common",
    "Very common",
)

COMMONALITY_RUBRIC: tuple[str, ...] = (
    "Rare: very few people carry this name even in its primary country of origin.",
    "Uncommon: recognizable as a real name, but heard infrequently in everyday life.",
    "Common: regularly encountered in everyday life across its primary country of origin.",
    "Very common: among the most widespread, top-ranked names in its primary country of origin.",
)


class NameSplitOption(NamedTuple):
    order: Literal["given_first", "family_first"]
    given_indices: tuple[int, ...]
    family_indices: tuple[int, ...]


def build_candidate_name_splits(tokens: tuple[str, ...]) -> tuple[NameSplitOption, ...]:
    token_count = len(tokens)
    if token_count < 2:
        return ()

    splits: list[NameSplitOption] = []
    for split_at in range(1, token_count):
        splits.append(
            NameSplitOption(
                order="given_first",
                given_indices=tuple(range(0, split_at)),
                family_indices=tuple(range(split_at, token_count)),
            )
        )
        splits.append(
            NameSplitOption(
                order="family_first",
                given_indices=tuple(range(split_at, token_count)),
                family_indices=tuple(range(0, split_at)),
            )
        )
    return tuple(splits)


def build_decision_request(validated_name: ValidatedName) -> DecisionRequest:
    tokens = validated_name.tokens
    questions: dict[str, DecisionQuestion] = {
        "is_real_name": NoulQuestion(
            instructions="Is this input a real human personal name?",
            criteria=NoulCriteria(
                true_description=(
                    "A real human given name, family surname, or full personal name "
                    "from any language or culture."
                ),
                false_description=(
                    "An everyday object, place, brand, greeting, job title, "
                    "random letters, or word not used as a person's name."
                ),
            ),
        ),
    }

    for index, token in enumerate(tokens):
        questions[f"token_{index}_role"] = ChoiceQuestion(
            instructions=f"Role of '{token}' in this personal name.",
            criteria={
                "given_name": "A personal given, first, or middle name.",
                "family_name": (
                    "A family surname, including multi-word surname particles "
                    "such as Van, Der, De, or Von."
                ),
            },
        )

    if len(tokens) >= 2:
        questions["name_order"] = ChoiceQuestion(
            instructions="Order in which this personal name is written.",
            criteria={
                "given_first": ("Given name appears before family name (standard Western order)."),
                "family_first": (
                    "Family name appears before given name "
                    "(e.g. Hungarian, East Asian, or reversed surname-first order)."
                ),
            },
        )

    questions["country_of_origin"] = ChoiceQuestion(
        instructions=(
            "Primary country associated with this personal name by linguistic or cultural origin."
        ),
        criteria=COUNTRY_CHOICE_CRITERIA,
    )

    questions["sex"] = ChoiceQuestion(
        instructions="Typical biological sex associated with the given name.",
        criteria={
            "male": "Predominantly used for males.",
            "female": "Predominantly used for females.",
        },
    )

    questions["birth_decade"] = ScoreQuestion(
        instructions="Most likely birth decade for a person with this given name.",
        criteria=list(DECADE_RUBRIC),
    )

    questions["commonality"] = ScoreQuestion(
        instructions="How common this personal name is within its primary country of origin.",
        criteria=list(COMMONALITY_RUBRIC),
    )

    return DecisionRequest(
        input_text=validated_name.display_name,
        questions=questions,
    )
