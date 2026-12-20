import re
import unicodedata

from schemas.name_input import ValidatedName

MAX_NAME_TOKENS = 4
MAX_INPUT_LENGTH = 100
MAX_TOKEN_LENGTH = 40

# Collapses repeated whitespace (spaces, tabs, newlines) into a single space.
WHITESPACE_PATTERN = re.compile(r"\s+")

# Splits a token on internal hyphens or apostrophes (e.g. Marc-Anthony, O'Connor).
INTERNAL_SEPARATOR_PATTERN = re.compile(r"[-'’]")


class InvalidNameInputError(ValueError):
    pass


def clean_display_name(raw_input: str) -> str:
    nfc_text = unicodedata.normalize("NFC", raw_input)
    return WHITESPACE_PATTERN.sub(" ", nfc_text.strip())


def normalize_name_input(raw_input: str) -> str:
    cleaned = clean_display_name(raw_input)
    return cleaned.replace("’", "'").lower()


def is_valid_name_segment(segment: str) -> bool:
    if not segment:
        return False
    if not unicodedata.category(segment[0]).startswith("L"):
        return False
    return all(unicodedata.category(character)[0] in ("L", "M") for character in segment[1:])


def is_valid_name_token(token: str) -> bool:
    if not token or len(token) > MAX_TOKEN_LENGTH:
        return False
    segments = INTERNAL_SEPARATOR_PATTERN.split(token)
    return all(is_valid_name_segment(segment) for segment in segments)


def validate_name_input(raw_input: str) -> ValidatedName:
    display_name = clean_display_name(raw_input)
    if not display_name:
        raise InvalidNameInputError("Please enter a name.")
    if len(display_name) > MAX_INPUT_LENGTH:
        raise InvalidNameInputError(f"Name must be at most {MAX_INPUT_LENGTH} characters long.")

    tokens = tuple(display_name.split(" "))
    if len(tokens) > MAX_NAME_TOKENS:
        raise InvalidNameInputError(
            f"Please enter at most {MAX_NAME_TOKENS} space-separated words."
        )

    for token in tokens:
        if not is_valid_name_token(token):
            raise InvalidNameInputError(
                "Use letters only, with optional hyphens or apostrophes inside a word."
            )

    return ValidatedName(
        user_input=raw_input,
        display_name=display_name,
        normalized_input=normalize_name_input(raw_input),
        tokens=tokens,
    )
