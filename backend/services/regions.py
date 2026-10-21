"""
Which CottonKavach features a farm can use, based on its state.

Project decision (see "KapasKavach – Updated Project Plan"): disease
detection, pest/disease early warning and treatment recommendations are
trained and validated on Maharashtra data, so they are offered only there.
Everything else is open to cotton farmers anywhere in India.

Change MAHARASHTRA_ONLY_STATES here to roll those features out further.
"""

MAHARASHTRA_ONLY_STATES = {"maharashtra"}

REGIONAL_FEATURES = (
    "disease_detection",
    "pest_warning",
    "treatment_recommendations",
)


def normalize_state(state: str | None) -> str | None:
    if not state:
        return None
    return " ".join(state.split()).title()


def is_supported_region(state: str | None) -> bool:
    return bool(state) and state.strip().lower() in MAHARASHTRA_ONLY_STATES


def features_for_state(state: str | None) -> dict[str, bool]:
    regional = is_supported_region(state)
    return {feature: regional for feature in REGIONAL_FEATURES}
