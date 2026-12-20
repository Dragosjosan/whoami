from data.countries import COUNTRIES
from services.question_builder import (
    build_candidate_name_splits,
    build_position_neutral_state,
)
from services.validation_service import validate_name_input


def test_country_list_stays_within_decision_model_choice_limit() -> None:
    assert 2 <= len(COUNTRIES) <= 255


def test_position_neutral_state_is_order_invariant() -> None:
    forward = build_position_neutral_state(validate_name_input("Diana Iacob"))
    reversed_order = build_position_neutral_state(validate_name_input("Iacob Diana"))

    assert forward == reversed_order


def test_multi_token_splits_cover_given_first_and_family_first_orders() -> None:
    splits = build_candidate_name_splits(("Jean-Luc", "Van", "Der", "Berg"))

    assert len(splits) == 6
    assert splits["given_first_1"].given_text == "Jean-Luc"
    assert splits["given_first_1"].family_text == "Van Der Berg"
    assert splits["family_first_1"].family_text == "Jean-Luc"
    assert splits["family_first_1"].given_text == "Van Der Berg"
