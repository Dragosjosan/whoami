import pytest

from services.validation_service import (
    InvalidNameInputError,
    normalize_name_input,
    validate_name_input,
)


@pytest.mark.parametrize(
    ("raw_input", "expected_display", "expected_normalized", "expected_tokens"),
    [
        (
            "  Marc-Anthony   Smith ",
            "Marc-Anthony Smith",
            "marc-anthony smith",
            ("Marc-Anthony", "Smith"),
        ),
        (
            "Jean-Luc Van Der Berg",
            "Jean-Luc Van Der Berg",
            "jean-luc van der berg",
            ("Jean-Luc", "Van", "Der", "Berg"),
        ),
        (
            "Juan Carlos García Márquez",
            "Juan Carlos García Márquez",
            "juan carlos garcía márquez",
            ("Juan", "Carlos", "García", "Márquez"),
        ),
        (
            "O'Connor",
            "O'Connor",
            "o'connor",
            ("O'Connor",),
        ),
        (
            "O’Connor",
            "O’Connor",
            "o'connor",
            ("O’Connor",),
        ),
        (
            "Dragoș Josan",
            "Dragoș Josan",
            "dragoș josan",
            ("Dragoș", "Josan"),
        ),
        (
            "Kovács János",
            "Kovács János",
            "kovács jános",
            ("Kovács", "János"),
        ),
        (
            "Élodie\tMüller",
            "Élodie Müller",
            "élodie müller",
            ("Élodie", "Müller"),
        ),
        (
            "Алексей Иванов",
            "Алексей Иванов",
            "алексей иванов",
            ("Алексей", "Иванов"),
        ),
        (
            "प्रिया शर्मा",
            "प्रिया शर्मा",
            "प्रिया शर्मा",
            ("प्रिया", "शर्मा"),
        ),
    ],
)
def test_accepts_valid_utf8_names(
    raw_input: str,
    expected_display: str,
    expected_normalized: str,
    expected_tokens: tuple[str, ...],
) -> None:
    validated = validate_name_input(raw_input)

    assert validated.user_input == raw_input
    assert validated.display_name == expected_display
    assert validated.normalized_input == expected_normalized
    assert validated.tokens == expected_tokens


def test_normalizes_decomposed_unicode_to_nfc() -> None:
    decomposed = "E\u0301lodie   Garci\u0301a"
    composed = "Élodie García"

    assert normalize_name_input(decomposed) == normalize_name_input(composed)


@pytest.mark.parametrize(
    "bad_input",
    [
        "",
        "   ",
        "One Two Three Four Five",
        "John123",
        "John Smith 2",
        "John $mith",
        "Anna%Maria",
        "Jean^Luc",
        "user@example.com",
        "John_Doe",
        "Dr. Smith",
        "-Smith",
        "Smith-",
        "Marc--Anthony",
        "O''Connor",
        "'Connor",
        "Connor'",
        "a" * 41,
        " ".join(["a" * 30] * 4),
    ],
)
def test_rejects_invalid_inputs(bad_input: str) -> None:
    with pytest.raises(InvalidNameInputError):
        validate_name_input(bad_input)
