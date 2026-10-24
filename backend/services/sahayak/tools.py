"""
Tools Kapas Sahayak can call: the app's own modules, so answers use this
farmer's field (stage, weather, pests, prices, accounts) and the official
guidance, not the model's memory.

Each tool returns a JSON-able dict. `Citations` gives every result an id
(S1, S2 … for guidance passages, F1, F2 … for farm data) that the answer
cites in square brackets and the app shows as sources.
"""
from dataclasses import dataclass, field
from datetime import date, timedelta

from fastapi import HTTPException
from sqlalchemy.orm import Session

from models.models import FarmerProfile
from services import crop_stage, regions, weather
from services.sahayak import knowledge

PRICE_FRESH_DAYS = 10
MAX_MARKETS = 6


@dataclass
class Citations:
    sources: dict[str, dict] = field(default_factory=dict)
    _counts: dict[str, int] = field(default_factory=dict)

    def add(self, prefix: str, source: dict) -> str:
        self._counts[prefix] = self._counts.get(prefix, 0) + 1
        cite_id = f"{prefix}{self._counts[prefix]}"
        self.sources[cite_id] = source
        return cite_id


@dataclass
class Context:
    db: Session
    user_id: str
    lang: str
    profile: FarmerProfile | None
    citations: Citations

    @property
    def stage_info(self) -> dict | None:
        sowing = crop_stage.parse_sowing_date(self.profile.sowing_date if self.profile else None)
        return crop_stage.crop_stage(sowing) if sowing else None


def _farm_source(ctx: Context, title: str, publisher: str, url: str | None = None) -> str:
    return ctx.citations.add("F", {"kind": "farm", "title": title, "publisher": publisher, "url": url})


def search_cotton_guidance(ctx: Context, query: str) -> dict:
    results = []
    for passage in knowledge.search(query, k=4, lang=ctx.lang):
        cite_id = ctx.citations.add("S", {
            "kind": passage["kind"],
            "title": passage["title"],
            "passage_id": passage["id"],
            **passage["source"],
        })
        results.append({"id": cite_id, "title": passage["title"], "text": passage["text"]})
    return {"passages": results} if results else {"passages": [], "note": "Nothing found. Try other words."}


def get_my_farm(ctx: Context) -> dict:
    p = ctx.profile
    if not p:
        return {"profile": None, "note": "The farmer has not filled in a farm profile yet."}
    stage = ctx.stage_info
    return {
        "id": _farm_source(ctx, "Your farm profile", "CottonKavach"),
        "name": p.name,
        "village": p.village,
        "taluka": p.taluka,
        "district": p.district,
        "state": p.state,
        "farm_size_acres": p.farm_size_acres,
        "soil_type": p.soil_type,
        "irrigation": p.irrigation_method,
        "cotton_variety": p.cotton_variety,
        "sowing_date": p.sowing_date,
        "crop_stage": stage,
        "today": date.today().isoformat(),
        "features_in_this_state": regions.features_for_state(p.state),
    }


def get_weather_and_spray_times(ctx: Context) -> dict:
    p = ctx.profile
    if not p or not (p.district or p.state):
        return {"available": False, "reason": "Add the farm's district to the profile first."}
    stage = ctx.stage_info
    try:
        data = weather.farm_weather(p.district, p.state, stage["stage"] if stage else None)
    except weather.WeatherError as exc:
        return {"available": False, "reason": str(exc)}
    return {
        "id": _farm_source(ctx, f"Weather forecast for {data['location'].get('name', p.district)}", "Open-Meteo", "https://open-meteo.com"),
        "now": data["current"],
        "next_days": data["daily"][:5],
        "spray_windows": data["spray"],
        "alerts": data["alerts"],
        "spray_rules": "Good to spray: no rain for 4 hours, wind 3-15 km/h, gusts up to 25 km/h, 32°C or cooler, 06:00-18:00.",
    }


def get_pest_risk(ctx: Context) -> dict:
    from routes.pests import get_pest_risk as pest_route

    try:
        data = pest_route(ctx.user_id, ctx.db)
    except HTTPException as exc:
        return {"available": False, "reason": exc.detail}
    return {
        "id": _farm_source(ctx, "Pest watch for your field", "CottonKavach (ICAR-CICR / NIPHM thresholds)"),
        **{k: data[k] for k in ("stage", "das", "weather_used", "pests", "etl")},
        "recent_counts": data["observations"][:5],
    }


def get_cotton_prices(ctx: Context) -> dict:
    from market.models import MandiPrice
    from market.services import msp

    state = (ctx.profile.state if ctx.profile else None) or "Maharashtra"
    cutoff = date.today() - timedelta(days=PRICE_FRESH_DAYS)
    rows = (
        ctx.db.query(MandiPrice)
        .filter(MandiPrice.state.ilike(state), MandiPrice.arrival_date >= cutoff)
        .order_by(MandiPrice.arrival_date.desc())
        .all()
    )
    latest: dict[str, MandiPrice] = {}
    for row in rows:
        latest.setdefault(row.market, row)
    district = (ctx.profile.district or "").lower() if ctx.profile else ""
    markets = sorted(
        latest.values(),
        key=lambda r: (district not in (r.district or "").lower(), -float(r.modal_price)),
    )[:MAX_MARKETS]

    result = {
        "id": _farm_source(ctx, f"Mandi cotton prices, {state}", "Agmarknet", "https://agmarknet.gov.in"),
        "state": state,
        "unit": "rupees per quintal",
        "markets": [
            {
                "market": r.market,
                "district": r.district,
                "date": r.arrival_date.isoformat(),
                "modal_price": float(r.modal_price),
                "min_price": float(r.min_price) if r.min_price is not None else None,
                "max_price": float(r.max_price) if r.max_price is not None else None,
            }
            for r in markets
        ],
    }
    if not markets:
        result["note"] = f"No mandi prices reported in {state} in the last {PRICE_FRESH_DAYS} days."
    try:
        info = msp.get_msp(state)
        result["msp"] = {"price": info.get("msp"), "season": info.get("season")}
    except msp.MspUnavailable:
        result["msp"] = None
    return result


def get_my_schemes(ctx: Context) -> dict:
    from routes.schemes import get_schemes

    data = get_schemes(ctx.user_id, ctx.db)
    passages = {p["id"]: p for p in knowledge.index().passages}
    schemes = []
    for scheme in data["schemes"]:
        passage = passages.get(f"scheme_{scheme['id']}:{ctx.lang}") or passages.get(f"scheme_{scheme['id']}:en")
        schemes.append({
            "name": passage["title"] if passage else scheme["id"],
            "details": passage["text"] if passage else None,
            "why_now": scheme["reasons"],
            "website": scheme["url"],
        })
    return {
        "id": _farm_source(ctx, "Schemes for your farm", "CottonKavach scheme guide"),
        "state_schemes_included": data["state_schemes_included"],
        "schemes": schemes,
        "helplines": data["helplines"],
    }


def get_my_farm_accounts(ctx: Context) -> dict:
    from routes.diary import finance_summary

    summary = finance_summary(ctx.user_id, ctx.db).model_dump(mode="json")
    return {"id": _farm_source(ctx, "Your farm diary", "CottonKavach"), "currency": "INR", **summary}


SEARCH_TOOL = {
    "name": "search_cotton_guidance",
    "description": (
        "Search official cotton guidance: the Govt. of India IPM package for cotton (NIPHM/DPPQS), "
        "the CottonKavach crop calendar, pest guide, spray safety, PMFBY claim steps, schemes, selling tips "
        "and helplines (in English, Marathi and Hindi). Search with short English keywords; for a Marathi or "
        "Hindi question, search again with the farmer's own words."
    ),
    "parameters": {
        "type": "object",
        "properties": {"query": {"type": "string", "description": "Keywords to search for"}},
        "required": ["query"],
    },
}

FARM_TOOLS = [
    {"name": "get_my_farm", "description": "The farmer's profile: place, acres, soil, irrigation, variety, sowing date, today's crop stage and days after sowing."},
    {"name": "get_weather_and_spray_times", "description": "Weather now and for the next days at the farm, good hours to spray in the next 3 days, and weather alerts."},
    {"name": "get_pest_risk", "description": "Pink bollworm, whitefly and jassid risk for this field from crop stage, weather and the farmer's trap counts (Maharashtra only)."},
    {"name": "get_cotton_prices", "description": "Latest cotton mandi prices in the farmer's state (nearby markets first) and the government MSP."},
    {"name": "get_my_schemes", "description": "Government schemes for this farmer, with why each matters now, and helplines."},
    {"name": "get_my_farm_accounts", "description": "This season's money spent, earned, profit and profit per acre from the farmer's diary."},
]

HANDLERS = {
    "search_cotton_guidance": search_cotton_guidance,
    "get_my_farm": get_my_farm,
    "get_weather_and_spray_times": get_weather_and_spray_times,
    "get_pest_risk": get_pest_risk,
    "get_cotton_prices": get_cotton_prices,
    "get_my_schemes": get_my_schemes,
    "get_my_farm_accounts": get_my_farm_accounts,
}


def run(ctx: Context, name: str, args: dict) -> dict:
    handler = HANDLERS.get(name)
    if not handler:
        return {"error": f"Unknown tool {name}"}
    try:
        return handler(ctx, **args)
    except Exception as exc:  # one failing source shouldn't stop the answer
        return {"error": f"{name} failed: {exc}"}
