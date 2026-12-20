from data.countries import find_country
from repositories.lookup_repository import LookupRepository
from schemas.decision import DecisionResponse
from schemas.lookup_response import (
    CountryOriginPrediction,
    DecadePopularity,
    NameLookupResponse,
    NamePartPrediction,
    SexPrediction,
)
from schemas.name_input import ValidatedName
from services.providers.base import DecisionModelProvider
from services.question_builder import (
    COMMONALITY_LABELS,
    DECADE_OPTIONS,
    NameSplitOption,
    build_candidate_name_splits,
    build_decision_request,
)
from services.validation_service import validate_name_input

MAX_ORIGINS = 4
MIN_ORIGIN_PERCENT = 2
PROBABILITY_FLOOR = 1e-6


def probability_to_percent(value: float) -> int:
    clamped = max(0.0, min(1.0, value))
    return round(clamped * 100)


def score_name_split(split: NameSplitOption, decision: DecisionResponse) -> float:
    order_answer = decision.choices.get("name_order")
    order_prob = order_answer.probabilities.get(split.order, 0.5) if order_answer else 0.5
    score = max(order_prob, PROBABILITY_FLOOR)

    for index in split.given_indices:
        role_answer = decision.choices.get(f"token_{index}_role")
        given_prob = role_answer.probabilities.get("given_name", 0.5) if role_answer else 0.5
        score *= max(given_prob, PROBABILITY_FLOOR)

    for index in split.family_indices:
        role_answer = decision.choices.get(f"token_{index}_role")
        family_prob = role_answer.probabilities.get("family_name", 0.5) if role_answer else 0.5
        score *= max(family_prob, PROBABILITY_FLOOR)

    return score


def select_best_name_split(
    tokens: tuple[str, ...],
    decision: DecisionResponse,
) -> NameSplitOption:
    candidates = build_candidate_name_splits(tokens)
    return max(candidates, key=lambda split: score_name_split(split, decision))


def build_name_parts(
    validated_name: ValidatedName,
    decision: DecisionResponse,
) -> tuple[list[NamePartPrediction], bool]:
    tokens = validated_name.tokens

    if len(tokens) == 1:
        role_answer = decision.choices.get("token_0_role")
        given_prob = role_answer.probabilities.get("given_name", 0.5) if role_answer else 0.5
        given_percent = probability_to_percent(given_prob)
        family_percent = 100 - given_percent
        is_surname_only = family_percent > given_percent

        parts = [
            NamePartPrediction(role="Given name", probability=given_percent),
            NamePartPrediction(role="Family name", probability=family_percent),
        ]
        parts.sort(key=lambda part: part.probability, reverse=True)
        return parts, is_surname_only

    chosen_split = select_best_name_split(tokens, decision)
    given_value = " ".join(tokens[index] for index in chosen_split.given_indices)
    family_value = " ".join(tokens[index] for index in chosen_split.family_indices)

    given_scores = [
        decision.choices[f"token_{index}_role"].probabilities.get("given_name", 0.5)
        for index in chosen_split.given_indices
        if f"token_{index}_role" in decision.choices
    ]
    family_scores = [
        decision.choices[f"token_{index}_role"].probabilities.get("family_name", 0.5)
        for index in chosen_split.family_indices
        if f"token_{index}_role" in decision.choices
    ]

    given_percent = probability_to_percent(
        sum(given_scores) / len(given_scores) if given_scores else 0.5
    )
    family_percent = probability_to_percent(
        sum(family_scores) / len(family_scores) if family_scores else 0.5
    )

    parts = [
        NamePartPrediction(role="Given name", value=given_value, probability=given_percent),
        NamePartPrediction(role="Family name", value=family_value, probability=family_percent),
    ]
    return parts, False


def build_country_origins(decision: DecisionResponse) -> list[CountryOriginPrediction]:
    origin_answer = decision.choices.get("country_of_origin")
    if origin_answer is None:
        return []

    ranked_codes = sorted(
        origin_answer.probabilities.items(),
        key=lambda item: item[1],
        reverse=True,
    )

    origins: list[CountryOriginPrediction] = []
    for code, probability in ranked_codes:
        country = find_country(code)
        if country is None:
            continue
        percent = probability_to_percent(probability)
        if origins and percent < MIN_ORIGIN_PERCENT:
            break
        origins.append(
            CountryOriginPrediction(
                code=country.code,
                name=country.name,
                probability=percent,
                lat=country.lat,
                lon=country.lon,
            )
        )
        if len(origins) >= MAX_ORIGINS:
            break

    return origins


def build_sex_prediction(decision: DecisionResponse, is_surname_only: bool) -> SexPrediction | None:
    if is_surname_only:
        return None

    sex_answer = decision.choices.get("sex")
    male_prob = sex_answer.probabilities.get("male", 0.5) if sex_answer else 0.5
    male_percent = probability_to_percent(male_prob)
    female_percent = 100 - male_percent

    return SexPrediction(
        label="Male" if male_percent >= female_percent else "Female",
        male=male_percent,
        female=female_percent,
        applicable=True,
    )


def build_decade_popularity(
    decision: DecisionResponse,
    is_surname_only: bool,
) -> list[DecadePopularity]:
    if is_surname_only:
        return []

    score_answer = decision.scores.get("birth_decade")
    if score_answer is not None and score_answer.probabilities:
        return [
            DecadePopularity(
                decade=decade,
                probability=probability_to_percent(score_answer.probabilities.get(index, 0.0)),
            )
            for index, decade in enumerate(DECADE_OPTIONS)
        ]

    choice_answer = decision.choices.get("birth_decade")
    if choice_answer is not None:
        return [
            DecadePopularity(
                decade=decade,
                probability=probability_to_percent(choice_answer.probabilities.get(decade, 0.0)),
            )
            for decade in DECADE_OPTIONS
        ]

    return []


def build_commonality(decision: DecisionResponse) -> tuple[int, str]:
    score_answer = decision.scores.get("commonality")
    raw_score = score_answer.score if score_answer is not None else 1.0
    tier = max(1, min(len(COMMONALITY_LABELS), round(raw_score) + 1))
    return tier, COMMONALITY_LABELS[tier - 1]


class LookupService:
    def __init__(
        self,
        repository: LookupRepository,
        provider: DecisionModelProvider,
        cache_ttl_days: int = 30,
        min_name_probability: float = 0.5,
    ) -> None:
        self.repository = repository
        self.provider = provider
        self.cache_ttl_days = cache_ttl_days
        self.min_name_probability = min_name_probability

    def lookup_name(self, raw_input: str) -> NameLookupResponse:
        validated = validate_name_input(raw_input)

        cached_record = self.repository.find_fresh_lookup(
            normalized_input=validated.normalized_input,
            llm_model=self.provider.model_name,
            max_age_days=self.cache_ttl_days,
        )
        if cached_record is not None:
            response = NameLookupResponse.model_validate(cached_record.result)
            return response.model_copy(update={"cached": True})

        decision_request = build_decision_request(validated)
        decision_response = self.provider.evaluate_questions(decision_request)
        response = self.build_lookup_response(validated, decision_response)

        self.repository.save_lookup(
            user_input=validated.user_input,
            normalized_input=validated.normalized_input,
            llm_model=self.provider.model_name,
            request_payload=decision_request.model_dump(mode="json"),
            result=response.model_dump(mode="json"),
        )
        return response

    def build_lookup_response(
        self,
        validated: ValidatedName,
        decision: DecisionResponse,
    ) -> NameLookupResponse:
        is_name_answer = decision.nouls.get("is_real_name")
        is_name_probability = is_name_answer.probability if is_name_answer else 0.0
        single_token = len(validated.tokens) == 1

        if is_name_probability < self.min_name_probability:
            return NameLookupResponse(
                display_name=validated.display_name,
                is_name=False,
                single_token=single_token,
                reason=(
                    f'"{validated.display_name}" does not appear to be a personal name. '
                    "Enter a first name, last name, or full name."
                ),
                cached=False,
                model_used=self.provider.model_name,
            )

        parts, is_surname_only = build_name_parts(validated, decision)
        origins = build_country_origins(decision)
        sex = build_sex_prediction(decision, is_surname_only)
        decades = build_decade_popularity(decision, is_surname_only)
        commonality, commonality_label = build_commonality(decision)

        return NameLookupResponse(
            display_name=validated.display_name,
            is_name=True,
            single_token=single_token,
            parts=parts,
            origins=origins,
            sex=sex,
            commonality=commonality,
            commonality_label=commonality_label,
            decades=decades,
            cached=False,
            model_used=self.provider.model_name,
        )
