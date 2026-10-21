"""
Cotton market news, in the farmer's language, from Google News search feeds.

Google News RSS is free and needs no key, and it returns Marathi and Hindi
articles from regional papers (Agrowon, Lokmat, Dainik Bhaskar ...) as well
as English trade news. Its terms allow personal, non-commercial use, which
fits this research prototype; a production app needs a licensed feed (or
the publishers' own RSS) instead. Swap `_fetch_feed` to change source.

Only headlines, the publisher and a link go to the farmer. CottonKavach does
not check or summarise the articles, and the page says so.
"""
import re
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlencode

import httpx

FEED_URL = "https://news.google.com/rss/search"
CACHE_SECONDS = 3600
MAX_ITEMS = 20

# Two searches per language, merged. "when:30d" keeps them to the last month.
QUERIES = {
    "en": ["cotton price India when:30d", "cotton mandi OR CCI OR MSP when:30d"],
    "mr": ["कापूस बाजारभाव when:30d", "कापसाचे दर when:30d"],
    "hi": ["कपास भाव मंडी when:30d", "नरमा भाव when:30d"],
}
# Search results drift off-topic (share prices, fuel rates), so a headline is
# kept only if it names cotton. Marathi stems cover कापसाला, कापसाचे, ...
COTTON_WORDS = {
    "en": ("cotton", "kapas"),
    "mr": ("कापूस", "कापस", "cotton"),
    "hi": ("कपास", "नरमा", "नरमे", "cotton"),
}
LOCALES = {
    "en": {"hl": "en-IN", "gl": "IN", "ceid": "IN:en"},
    "mr": {"hl": "mr", "gl": "IN", "ceid": "IN:mr"},
    "hi": {"hl": "hi", "gl": "IN", "ceid": "IN:hi"},
}

_cache: dict[str, tuple[float, list[dict]]] = {}


class NewsUnavailable(Exception):
    pass


def _fetch_feed(lang: str, query: str) -> str:
    url = f"{FEED_URL}?{urlencode({'q': query, **LOCALES[lang]})}"
    response = httpx.get(url, timeout=15, follow_redirects=True)
    response.raise_for_status()
    return response.text


def _clean_title(title: str, source: str | None) -> str:
    # Google appends " - Publisher" to every headline; the source is shown separately.
    if source and title.endswith(f" - {source}"):
        title = title[: -len(source) - 3]
    return re.sub(r"\s+", " ", title).strip()


def _parse(xml_texts: list[str], lang: str) -> list[dict]:
    items = []
    seen_titles = set()

    for item in (i for text in xml_texts for i in ET.fromstring(text).iter("item")):
        source_el = item.find("source")
        source = source_el.text.strip() if source_el is not None and source_el.text else None
        title = _clean_title(item.findtext("title", ""), source)
        link = item.findtext("link", "").strip()
        if not title or not link or title.lower() in seen_titles:
            continue
        if not any(word in title.lower() for word in COTTON_WORDS[lang]):
            continue
        seen_titles.add(title.lower())

        published = None
        pub_text = item.findtext("pubDate")
        if pub_text:
            try:
                published = parsedate_to_datetime(pub_text).astimezone(timezone.utc)
            except (TypeError, ValueError):
                pass

        items.append({
            "title": title,
            "link": link,
            "source": source,
            "source_url": source_el.get("url") if source_el is not None else None,
            "published_at": published.isoformat().replace("+00:00", "Z") if published else None,
        })

    items.sort(key=lambda i: i["published_at"] or "", reverse=True)
    return items[:MAX_ITEMS]


def get_news(lang: str) -> dict:
    """Latest cotton market headlines for `lang` (en, mr or hi), cached for an hour."""
    lang = lang if lang in QUERIES else "en"
    now = time.time()
    cached = _cache.get(lang)
    if cached and now - cached[0] < CACHE_SECONDS:
        return {"lang": lang, "items": cached[1], "fetched_at": cached[0]}

    try:
        items = _parse([_fetch_feed(lang, q) for q in QUERIES[lang]], lang)
    except (httpx.HTTPError, ET.ParseError) as exc:
        if cached:  # serve stale headlines rather than nothing
            return {"lang": lang, "items": cached[1], "fetched_at": cached[0], "stale": True}
        raise NewsUnavailable(str(exc)) from exc

    _cache[lang] = (now, items)
    return {"lang": lang, "items": items, "fetched_at": now}


def fetched_at_iso(timestamp: float) -> str:
    return datetime.fromtimestamp(timestamp, tz=timezone.utc).isoformat().replace("+00:00", "Z")
