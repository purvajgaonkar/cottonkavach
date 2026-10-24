"""
Seed-cotton yield estimate from boll counts (module 7).

The standard field method used by cotton extension services:

    yield = plants per acre x bolls per plant x weight of one boll

  - plants per acre comes from the row and plant spacing, less the share of
    gaps (missing or dead plants);
  - bolls per plant is the farmer's average count: open bolls plus green
    bolls bigger than a marble, on 5 plants in each of 4 spots (20 plants);
  - one boll gives about 4-5 g of seed cotton in Bt hybrids, depending on
    variety and season (University of Florida extension uses 4 g as a typical
    boll; Beltwide trials report 4.8-5.6 g). If the farmer weighs the cotton
    from 50 open bolls, that weight is used instead of the range.

Counts vary across a field and not every green boll opens, so the result is
a range, best counted from boll development onwards. It is not a guarantee.
"""
SQ_M_PER_ACRE = 4046.86
GRAMS_PER_QUINTAL = 100_000

BOLL_WEIGHT_RANGE_G = (4.0, 5.0)
# When the farmer weighed bolls, +-10% for field variation.
WEIGHED_MARGIN = 0.10

BEST_STAGES = {"boll_development", "boll_opening", "season_end"}


def plants_per_acre(row_spacing_cm: float, plant_spacing_cm: float, gap_percent: float = 0) -> int:
    area_per_plant_m2 = (row_spacing_cm / 100) * (plant_spacing_cm / 100)
    return round(SQ_M_PER_ACRE / area_per_plant_m2 * (1 - gap_percent / 100))


def estimate(
    row_spacing_cm: float,
    plant_spacing_cm: float,
    bolls_per_plant: float,
    gap_percent: float = 0,
    boll_weight_g: float | None = None,
    acres: float | None = None,
) -> dict:
    plants = plants_per_acre(row_spacing_cm, plant_spacing_cm, gap_percent)
    if boll_weight_g:
        low_g, high_g = boll_weight_g * (1 - WEIGHED_MARGIN), boll_weight_g * (1 + WEIGHED_MARGIN)
    else:
        low_g, high_g = BOLL_WEIGHT_RANGE_G

    bolls = plants * bolls_per_plant
    low = bolls * low_g / GRAMS_PER_QUINTAL
    high = bolls * high_g / GRAMS_PER_QUINTAL
    return {
        "plants_per_acre": plants,
        "bolls_per_acre": round(bolls),
        "boll_weight_g": [round(low_g, 2), round(high_g, 2)],
        "boll_weight_measured": bool(boll_weight_g),
        "quintals_per_acre": [round(low, 1), round(high, 1)],
        "acres": acres,
        "quintals_total": [round(low * acres, 1), round(high * acres, 1)] if acres else None,
    }
