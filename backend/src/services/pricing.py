PRICE_PER_MILLION_INPUT_TOKENS_USD: tuple[tuple[str, float], ...] = (
    ("jev", 0.042),
    ("gemini-decision", 0.10),
)


def calculate_lookup_cost_usd(llm_model: str, input_tokens: int) -> float:
    if input_tokens <= 0:
        return 0.0

    normalized_model = llm_model.strip().lower()
    for prefix, price_per_million in PRICE_PER_MILLION_INPUT_TOKENS_USD:
        if normalized_model.startswith(prefix):
            return round((input_tokens / 1_000_000) * price_per_million, 8)
    return 0.0
