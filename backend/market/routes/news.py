"""Cotton market news headlines (India-wide), in English, Marathi or Hindi."""
from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from market.services import news

router = APIRouter(prefix="/api/market/news", tags=["market"])


@router.get("")
def get_news(lang: Literal["en", "mr", "hi"] = Query("en")):
    try:
        data = news.get_news(lang)
    except news.NewsUnavailable:
        raise HTTPException(status_code=503, detail="News is not available right now.")
    return {
        "lang": data["lang"],
        "items": data["items"],
        "fetched_at": news.fetched_at_iso(data["fetched_at"]),
        "stale": data.get("stale", False),
    }
