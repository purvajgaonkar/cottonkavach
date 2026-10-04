"""
Pest early warning for cotton (module 6): pink bollworm, whitefly, jassid.

Risk combines three signals, and every result lists the reasons behind it
(explainable AI, module 15):

  1. Crop stage — each pest attacks particular stages.
  2. The 7-day forecast — hot, dry weather favours whitefly; warm, humid
     weather favours jassids; heavy rain knocks sucking pests down.
  3. The farmer's own field counts against the economic threshold level
     (ETL) from the ICAR-CICR / NIPHM cotton IPM package.

Weather and stage alone can raise risk only to "medium". "high" needs a
field count at or above the ETL — the point at which control is
economically justified.

This is rule-based. The plan's optional research extension (forecasting
from historical trap and weather data) would replace `_weather_reasons`.
"""
from datetime import date, timedelta

LEVELS = ("low", "medium", "high")

# Observation kinds the farmer can record, with their ETL and pest.
OBSERVATIONS = {
    # Average male moths per pheromone trap per night (ETL: 8 for 3 nights).
    "pbw_trap": {"pest": "pink_bollworm", "etl": 8},
    # Percent rosette flowers or damaged green bolls.
    "pbw_damage": {"pest": "pink_bollworm", "etl": 10},
    # Average adults per leaf (ETL: 8–10; the lower bound is used).
    "whitefly": {"pest": "whitefly", "etl": 8},
    # Average nymphs per leaf.
    "jassid": {"pest": "jassid", "etl": 2},
}

SUSCEPTIBLE_STAGES = {
    "pink_bollworm": {"squaring", "flowering", "boll_development", "boll_opening"},
    "whitefly": {"vegetative", "squaring", "flowering", "boll_development"},
    "jassid": {"vegetative", "squaring", "flowering"},
}

# Pink bollworm larvae feed inside flowers and green bolls, so these stages
# carry risk even before traps show it.
PBW_PEAK_STAGES = {"flowering", "boll_development"}

RECENT_DAYS = 7

HOT_DRY_TMAX = 32
HOT_DRY_RAIN_MM = 10
HUMID_RH = 70
HUMID_TMAX_RANGE = (28, 34)
HEAVY_RAIN_WEEK_MM = 50


def _raise(level: str, to: str) -> str:
    return to if LEVELS.index(to) > LEVELS.index(level) else level


def _lower(level: str) -> str:
    return LEVELS[max(0, LEVELS.index(level) - 1)]


def _week_weather(daily: list[dict]) -> dict:
    week = daily[:7]

    def mean(key):
        values = [d[key] for d in week if d.get(key) is not None]
        return sum(values) / len(values) if values else None

    return {
        "tmax_mean": mean("temp_max"),
        "rain_sum": sum(d.get("rain_mm") or 0 for d in week),
        "humidity_mean": mean("humidity_mean"),
    }


def _weather_reasons(pest: str, weather: dict) -> tuple[list[dict], bool]:
    """(reasons that raise risk, whether heavy rain suppresses it)."""

    reasons = []
    tmax, rain, rh = weather["tmax_mean"], weather["rain_sum"], weather["humidity_mean"]

    if pest == "whitefly" and tmax is not None and tmax >= HOT_DRY_TMAX and rain < HOT_DRY_RAIN_MM:
        reasons.append({"code": "weather_hot_dry", "value": round(tmax), "extra": round(rain)})

    if (
        pest == "jassid"
        and rh is not None
        and tmax is not None
        and rh >= HUMID_RH
        and HUMID_TMAX_RANGE[0] <= tmax <= HUMID_TMAX_RANGE[1]
    ):
        reasons.append({"code": "weather_humid_warm", "value": round(rh), "extra": round(tmax)})

    suppressed = pest in ("whitefly", "jassid") and rain >= HEAVY_RAIN_WEEK_MM
    return reasons, suppressed


def assess(stage: str | None, daily: list[dict], observations: list[dict], today: date | None = None) -> list[dict]:
    """
    Risk for each pest. `observations` are dicts with kind, count and
    observed_on (date), newest first.
    """

    today = today or date.today()
    weather = _week_weather(daily) if daily else None
    recent_cutoff = today - timedelta(days=RECENT_DAYS)

    results = []
    for pest, stages in SUSCEPTIBLE_STAGES.items():
        kinds = [k for k, v in OBSERVATIONS.items() if v["pest"] == pest]
        latest = {}
        for obs in observations:
            if obs["kind"] in kinds and obs["kind"] not in latest:
                latest[obs["kind"]] = obs

        result = {"pest": pest, "level": "low", "reasons": [], "observation_kinds": kinds}

        if stage not in stages:
            result["reasons"].append({"code": "stage_not_susceptible"})
            results.append(result)
            continue

        level = "low"
        reasons = [{"code": "stage_susceptible"}]

        if pest == "pink_bollworm" and stage in PBW_PEAK_STAGES:
            level = "medium"
            reasons.append({"code": "pbw_peak_stage"})

        suppressed = False
        if weather:
            weather_reasons, suppressed = _weather_reasons(pest, weather)
            if weather_reasons:
                level = _raise(level, "medium")
                reasons.extend(weather_reasons)

        counted = False
        count_level = "low"
        for kind in kinds:
            obs = latest.get(kind)
            if not obs or obs["observed_on"] < recent_cutoff:
                continue
            counted = True
            etl = OBSERVATIONS[kind]["etl"]
            detail = {"kind": kind, "value": obs["count"], "etl": etl}
            if obs["count"] >= etl:
                count_level = _raise(count_level, "high")
                reasons.append({"code": "count_above_etl", **detail})
            elif obs["count"] >= etl / 2:
                count_level = _raise(count_level, "medium")
                reasons.append({"code": "count_near_etl", **detail})
            else:
                reasons.append({"code": "count_below_etl", **detail})

        if count_level == "high":
            level = "high"
        else:
            level = _raise(level, count_level)
            if suppressed:
                level = _lower(level)
                reasons.append({"code": "heavy_rain_suppresses", "value": round(weather["rain_sum"])})

        if not counted:
            reasons.append({"code": "no_recent_count"})

        result["level"] = level
        result["reasons"] = reasons
        results.append(result)

    return results
