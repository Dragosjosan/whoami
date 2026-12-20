from data.countries import COUNTRIES
from services.question_builder import build_candidate_name_splits


def test_country_list_stays_within_decision_model_choice_limit() -> None:
    assert 2 <= len(COUNTRIES) <= 255


def test_multi_token_splits_cover_given_first_and_family_first_orders() -> None:
    splits = build_candidate_name_splits(("Jean-Luc", "Van", "Der", "Berg"))

    assert len(splits) == 6
    assert any(
        split.order == "given_first"
        and split.given_indices == (0,)
        and split.family_indices == (1, 2, 3)
        for split in splits
    )
    assert any(
        split.order == "family_first"
        and split.family_indices == (0,)
        and split.given_indices == (1, 2, 3)
        for split in splits
    )
