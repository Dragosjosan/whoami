import time

from loguru import logger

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
from services.pricing import calculate_lookup_cost_usd
from services.providers.base import DecisionModelProvider
from services.question_builder import (
    COMMONALITY_LABELS,
    DECADE_OPTIONS,
    build_candidate_name_splits,
    build_decision_request,
)
from services.validation_service import normalize_name_input, validate_name_input

MAX_ORIGINS = 4
MIN_ORIGIN_PERCENT = 2


def probability_to_percent(value: float) -> int:
    clamped = max(0.0, min(1.0, value))
    return round(clamped * 100)


def build_name_parts(
    validated_name: ValidatedName,
    decision: DecisionResponse,
) -> tuple[list[NamePartPrediction], tuple[int, ...]]:
    tokens = validated_name.tokens

    if len(tokens) == 1:
        role_answer = decision.choices.get("token_0_role")
        given_prob = role_answer.probabilities.get("given_name", 0.5) if role_answer else 0.5
        given_percent = probability_to_percent(given_prob)
        family_percent = 100 - given_percent
        given_indices = (0,) if given_percent >= family_percent else ()

        parts = [
            NamePartPrediction(role="Given name", probability=given_percent),
            NamePartPrediction(role="Family name", probability=family_percent),
        ]
        parts.sort(key=lambda part: part.probability, reverse=True)
        return parts, given_indices

    candidate_splits = build_candidate_name_splits(tokens)
    split_answer = decision.choices.get("best_first_last")
    selected_key = split_answer.choice if split_answer else "given_first_1"
    chosen_split = candidate_splits.get(selected_key) or next(iter(candidate_splits.values()))
    split_prob = split_answer.probabilities.get(chosen_split.key, 0.5) if split_answer else 0.5
    split_percent = probability_to_percent(split_prob)

    parts = [
        NamePartPrediction(
            role="Given name",
            value=chosen_split.given_text,
            probability=split_percent,
        ),
        NamePartPrediction(
            role="Family name",
            value=chosen_split.family_text,
            probability=split_percent,
        ),
    ]
    return parts, chosen_split.given_indices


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


def build_sex_prediction(
    decision: DecisionResponse,
    given_indices: tuple[int, ...],
) -> SexPrediction | None:
    if not given_indices:
        return None

    male_probs = [
        decision.choices[f"token_{index}_sex"].probabilities.get("male", 0.5)
        for index in given_indices
        if f"token_{index}_sex" in decision.choices
    ]
    male_prob = sum(male_probs) / len(male_probs) if male_probs else 0.5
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
    given_indices: tuple[int, ...],
) -> list[DecadePopularity]:
    if not given_indices:
        return []

    score_answers = [
        decision.scores[f"token_{index}_birth_decade"]
        for index in given_indices
        if f"token_{index}_birth_decade" in decision.scores
        and decision.scores[f"token_{index}_birth_decade"].probabilities
    ]
    if not score_answers:
        return []

    return [
        DecadePopularity(
            decade=decade,
            probability=probability_to_percent(
                sum(answer.probabilities.get(decade_index, 0.0) for answer in score_answers)
                / len(score_answers)
            ),
        )
        for decade_index, decade in enumerate(DECADE_OPTIONS)
    ]


def build_commonality(decision: DecisionResponse) -> tuple[int, str]:
    score_answer = decision.scores.get("commonality")
    raw_score = score_answer.score if score_answer is not None else 1.0
    tier = max(1, min(len(COMMONALITY_LABELS), round(raw_score) + 1))
    return tier, COMMONALITY_LABELS[tier - 1]


def is_matching_cached_response(
    cached_response: NameLookupResponse,
    validated: ValidatedName,
) -> bool:
    return normalize_name_input(cached_response.display_name) == validated.normalized_input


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
            if is_matching_cached_response(response, validated):
                logger.info(
                    "lookup cache_hit normalized={!r} model={}",
                    validated.normalized_input,
                    self.provider.model_name,
                )
                return response.model_copy(update={"cached": True})

        started_at = time.perf_counter()
        decision_request = build_decision_request(validated)
        decision_response = self.provider.evaluate_questions(decision_request)
        duration_ms = round((time.perf_counter() - started_at) * 1000)
        response = self.build_lookup_response(validated, decision_response)

        estimated_cost_usd = calculate_lookup_cost_usd(
            self.provider.model_name,
            decision_response.input_tokens,
        )
        self.repository.save_lookup(
            user_input=validated.user_input,
            normalized_input=validated.normalized_input,
            llm_model=self.provider.model_name,
            request_payload=decision_request.model_dump(mode="json"),
            result=response.model_dump(mode="json"),
            input_tokens=decision_response.input_tokens,
            estimated_cost_usd=estimated_cost_usd,
        )
        logger.info(
            "lookup cache_miss normalized={!r} model={} is_name={} "
            "input_tokens={} cost_usd={:.6f} duration_ms={}",
            validated.normalized_input,
            self.provider.model_name,
            response.is_name,
            decision_response.input_tokens,
            estimated_cost_usd,
            duration_ms,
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

        parts, given_indices = build_name_parts(validated, decision)
        origins = build_country_origins(decision)
        sex = build_sex_prediction(decision, given_indices)
        decades = build_decade_popularity(decision, given_indices)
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
