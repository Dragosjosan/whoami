from typing import NamedTuple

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
    key: str
    given_indices: tuple[int, ...]
    family_indices: tuple[int, ...]
    given_text: str
    family_text: str


def build_position_neutral_state(validated_name: ValidatedName) -> str:
    if len(validated_name.tokens) == 1:
        return f"Personal name candidate: {validated_name.display_name}"
    sorted_tokens = ", ".join(sorted(validated_name.tokens, key=str.lower))
    return f"Unordered words from a personal name candidate: {sorted_tokens}"


def build_candidate_name_splits(tokens: tuple[str, ...]) -> dict[str, NameSplitOption]:
    token_count = len(tokens)
    splits: dict[str, NameSplitOption] = {}
    if token_count < 2:
        return splits

    for split_at in range(1, token_count):
        given_first_key = f"given_first_{split_at}"
        given_indices = tuple(range(0, split_at))
        family_indices = tuple(range(split_at, token_count))
        splits[given_first_key] = NameSplitOption(
            key=given_first_key,
            given_indices=given_indices,
            family_indices=family_indices,
            given_text=" ".join(tokens[i] for i in given_indices),
            family_text=" ".join(tokens[i] for i in family_indices),
        )

        family_first_key = f"family_first_{split_at}"
        rev_family_indices = tuple(range(0, split_at))
        rev_given_indices = tuple(range(split_at, token_count))
        splits[family_first_key] = NameSplitOption(
            key=family_first_key,
            given_indices=rev_given_indices,
            family_indices=rev_family_indices,
            given_text=" ".join(tokens[i] for i in rev_given_indices),
            family_text=" ".join(tokens[i] for i in rev_family_indices),
        )

    return splits


def build_decision_request(validated_name: ValidatedName) -> DecisionRequest:
    tokens = validated_name.tokens
    questions: dict[str, DecisionQuestion] = {
        "is_real_name": NoulQuestion(
            instructions=f"Is '{validated_name.display_name}' a real human personal name?",
            criteria=NoulCriteria(
                true_description=(
                    "A real human given name, family surname, or full personal name "
                    "from any language or culture."
                ),
                false_description=(
                    "An everyday object, place, company/brand, greeting, job title, "
                    "random letters, or word not used as a person's name."
                ),
            ),
        ),
    }

    if len(tokens) == 1:
        questions["token_0_role"] = ChoiceQuestion(
            instructions=f"Is '{tokens[0]}' more commonly a given name or a family surname?",
            criteria={
                "given_name": "More commonly a personal given or first name.",
                "family_name": "More commonly a family surname.",
            },
        )
    else:
        candidate_splits = build_candidate_name_splits(tokens)
        questions["best_first_last"] = ChoiceQuestion(
            instructions=(
                "The words come from a person's name whose word order may be reversed "
                "(First Last OR Last First). Ignoring original input order, which combination "
                "is the most realistic First-Name + Family-Surname pair in real life?"
            ),
            criteria={
                key: (
                    f"First name is '{option.given_text}' and surname is '{option.family_text}' "
                    f"(written '{option.given_text} {option.family_text}')."
                )
                for key, option in candidate_splits.items()
            },
        )

    for index, token in enumerate(tokens):
        questions[f"token_{index}_sex"] = ChoiceQuestion(
            instructions=(
                f"If '{token}' is used as a personal given name, is it typically male or female?"
            ),
            criteria={
                "male": "Predominantly used for males.",
                "female": "Predominantly used for females.",
            },
        )
        questions[f"token_{index}_birth_decade"] = ScoreQuestion(
            instructions=f"Most likely birth decade for a person with the given name '{token}'.",
            criteria=list(DECADE_RUBRIC),
        )

    questions["country_of_origin"] = ChoiceQuestion(
        instructions=(
            "Primary country associated with this personal name by linguistic or cultural origin."
        ),
        criteria=COUNTRY_CHOICE_CRITERIA,
    )

    questions["commonality"] = ScoreQuestion(
        instructions="How common this personal name is within its primary country of origin.",
        criteria=list(COMMONALITY_RUBRIC),
    )

    return DecisionRequest(
        input_text=build_position_neutral_state(validated_name),
        questions=questions,
    )
