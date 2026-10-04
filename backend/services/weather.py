"""
Weather forecast and spray-window advice for a farm, from Open-Meteo.

Open-Meteo is free, needs no API key and covers all of India. The project
plan names IMD/Meghdoot (and MahaVedh village stations in Maharashtra) as the
target sources; their APIs need whitelisting, so this module is the
stand-in until access is granted. Swap `_fetch_forecast` to change source.

Spray rules (general pesticide-safety guidance used by state agricultural
universities and CIB&RC labels):
  - no rain for the next 4 hours, so the spray can dry on the leaves
  - wind between 3 and 15 km/h: stronger wind causes drift, dead calm lets
    fine droplets hang and drift unpredictably
  - temperature at or below 32 °C, so droplets don't evaporate and the
    sprayer isn't working in heat
  - daylight only, between 06:00 and 18:00
"""
import time
from datetime import datetime
from typing import Any

import httpx

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

FORECAST_CACHE_SECONDS = 3600

SPRAY_HOURS = range(6, 18)  # an hour slot starting 06:00 ... 17:00
RAIN_FREE_HOURS = 4
MAX_RAIN_MM = 0.2
MAX_RAIN_PROBABILITY = 40
MIN_WIND_KMH = 3
MAX_WIND_KMH = 15
MAX_GUST_KMH = 25
MAX_TEMP_C = 32

# Alert thresholds. Heavy rain follows IMD's "heavy" category (64.5 mm/day).
HEAVY_RAIN_MM = 64.5
HOT_DAY_C = 40
STRONG_WIND_KMH = 40
RAIN_SOON_PROBABILITY = 60

_geocode_cache: dict[tuple[str, str], dict | None] = {}
_forecast_cache: dict[tuple[float, float], tuple[float, dict]] = {}


class WeatherError(Exception):
    pass


def _get(url: str, params: dict) -> dict:
    try:
        with httpx.Client(timeout=20) as client:
            response = client.get(url, params=params)
    except httpx.RequestError as exc:
        raise WeatherError(f"Weather service unreachable: {exc}") from exc

    if response.status_code != 200:
        raise WeatherError(f"Weather service returned HTTP {response.status_code}")

    return response.json()


def geocode(district: str | None, state: str | None) -> dict | None:
    """Coordinates for a district (falling back to the state) in India."""

    key = ((district or "").strip().lower(), (state or "").strip().lower())
    if key in _geocode_cache:
        return _geocode_cache[key]

    place = None
    for name in filter(None, [district, state]):
        body = _get(
            GEOCODE_URL,
            {"name": name.strip(), "count": 10, "language": "en", "format": "json", "countryCode": "IN"},
        )
        results = body.get("results") or []
        # Prefer a match inside the farmer's state; many district names repeat.
        in_state = [r for r in results if state and (r.get("admin1") or "").lower() == state.strip().lower()]
        match = (in_state or results or [None])[0]
        if match:
            place = {
                "name": match["name"],
                "district": district,
                "state": match.get("admin1") or state,
                "latitude": match["latitude"],
                "longitude": match["longitude"],
            }
            break

    _geocode_cache[key] = place
    return place


def _fetch_forecast(latitude: float, longitude: float) -> dict:
    key = (round(latitude, 2), round(longitude, 2))
    cached = _forecast_cache.get(key)
    if cached and time.time() - cached[0] < FORECAST_CACHE_SECONDS:
        return cached[1]

    body = _get(
        FORECAST_URL,
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,weather_code",
            "hourly": "temperature_2m,precipitation_probability,precipitation,wind_speed_10m,wind_gusts_10m",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,"
            "precipitation_probability_max,wind_speed_10m_max,relative_humidity_2m_mean",
            "timezone": "Asia/Kolkata",
            "forecast_days": 7,
        },
    )

    _forecast_cache[key] = (time.time(), body)
    return body


def _hour_blockers(hourly: dict, i: int) -> list[str]:
    """Reasons the hour starting at index i is unsuitable for spraying."""

    blockers = []
    window = range(i, min(i + RAIN_FREE_HOURS, len(hourly["time"])))

    if any((hourly["precipitation"][j] or 0) > MAX_RAIN_MM for j in window) or any(
        (hourly["precipitation_probability"][j] or 0) > MAX_RAIN_PROBABILITY for j in window
    ):
        blockers.append("rain")

    wind = hourly["wind_speed_10m"][i] or 0
    gust = hourly["wind_gusts_10m"][i] or 0
    if wind > MAX_WIND_KMH or gust > MAX_GUST_KMH:
        blockers.append("wind_high")
    elif wind < MIN_WIND_KMH:
        blockers.append("wind_low")

    if (hourly["temperature_2m"][i] or 0) > MAX_TEMP_C:
        blockers.append("heat")

    return blockers


def spray_plan(hourly: dict, now: datetime, days: int = 3) -> list[dict]:
    """
    For today and the next days: the time windows good for spraying and, if
    there are none, the main reason why.
    """

    by_day: dict[str, list[tuple[int, list[str]]]] = {}

    for i, stamp in enumerate(hourly["time"]):
        moment = datetime.fromisoformat(stamp)
        if moment.hour not in SPRAY_HOURS or moment < now.replace(minute=0, second=0, microsecond=0):
            continue
        day = moment.date().isoformat()
        if day not in by_day and len(by_day) == days:
            break
        by_day.setdefault(day, []).append((moment.hour, _hour_blockers(hourly, i)))

    plan = []
    for day, hours in by_day.items():
        windows = []

        def close(start: int, end: int):
            if end - start >= 2:  # at least 2 hours to finish a spray round
                windows.append({"start": f"{start:02d}:00", "end": f"{end:02d}:00"})

        start = last_good = None
        for hour, blockers in hours:
            if not blockers:
                if start is None:
                    start = hour
                last_good = hour
            elif start is not None:
                close(start, last_good + 1)
                start = None
        if start is not None:
            close(start, last_good + 1)

        counts: dict[str, int] = {}
        for _, blockers in hours:
            for blocker in blockers:
                counts[blocker] = counts.get(blocker, 0) + 1

        plan.append(
            {
                "date": day,
                "windows": windows,
                "main_blocker": max(counts, key=counts.get) if counts and not windows else None,
            }
        )

    return plan


def alerts(daily: dict, crop_stage: str | None) -> list[dict]:
    found = []

    for i, day in enumerate(daily["time"]):
        rain = daily["precipitation_sum"][i] or 0
        if rain >= HEAVY_RAIN_MM:
            found.append({"type": "heavy_rain", "date": day, "value": rain})
        if (daily["temperature_2m_max"][i] or 0) >= HOT_DAY_C:
            found.append({"type": "heat", "date": day, "value": daily["temperature_2m_max"][i]})
        if (daily["wind_speed_10m_max"][i] or 0) >= STRONG_WIND_KMH:
            found.append({"type": "strong_wind", "date": day, "value": daily["wind_speed_10m_max"][i]})

    # Stage-aware: rain on open bolls stains lint and lowers its price.
    if crop_stage in ("boll_opening", "season_end"):
        for i, day in enumerate(daily["time"][:3]):
            if (daily["precipitation_probability_max"][i] or 0) >= RAIN_SOON_PROBABILITY:
                found.append({"type": "pick_before_rain", "date": day, "value": daily["precipitation_probability_max"][i]})
                break

    return found


def farm_weather(district: str | None, state: str | None, crop_stage: str | None = None) -> dict[str, Any]:
    place = geocode(district, state)
    if not place:
        raise WeatherError("Could not find the farm's location. Add your district to your profile.")

    body = _fetch_forecast(place["latitude"], place["longitude"])
    current = body["current"]
    daily = body["daily"]
    now = datetime.fromisoformat(current["time"])

    return {
        "location": place,
        "current": {
            "time": current["time"],
            "temperature": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"],
            "precipitation": current["precipitation"],
            "wind_speed": current["wind_speed_10m"],
            "weather_code": current["weather_code"],
        },
        "daily": [
            {
                "date": day,
                "weather_code": daily["weather_code"][i],
                "temp_max": daily["temperature_2m_max"][i],
                "temp_min": daily["temperature_2m_min"][i],
                "rain_mm": daily["precipitation_sum"][i],
                "rain_probability": daily["precipitation_probability_max"][i],
                "wind_max": daily["wind_speed_10m_max"][i],
                # .get: forecasts cached before this field was requested lack it
                "humidity_mean": (daily.get("relative_humidity_2m_mean") or [None] * len(daily["time"]))[i],
            }
            for i, day in enumerate(daily["time"])
        ],
        "spray": spray_plan(body["hourly"], now),
        "alerts": alerts(daily, crop_stage),
        "source": "Open-Meteo",
    }
