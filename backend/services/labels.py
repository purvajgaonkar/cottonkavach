"""
Pesticide and seed label check (USP 6).

Pesticide: the farmer types (or speaks) what the label says, e.g.
"Imidacloprid 17.8% SL". Each active ingredient is checked against the
CIB&RC lists in knowledge/pesticides.json: banned, restricted, registered
for cotton, registered only for other crops, or not found. It says nothing
about doses — that stays with the label and the KVK.

Seed: Bt cotton seed packets are checked for words that point to
herbicide-tolerant (HTBt / "BG-III" / "Roundup Ready") cotton, which GEAC
has not approved, so it is illegal to sell or sow in India.
"""
import json
import re
from difflib import SequenceMatcher
from functools import lru_cache

from services.labels_build import OUT as PESTICIDES_FILE

MATCH_CUTOFF = 0.84

FORMULATION_WORDS = {
    "ec", "sc", "sp", "sl", "wp", "wg", "wdg", "df", "sg", "gr", "g", "cs", "od", "fs", "zc", "dp", "ew", "me",
    "se", "zw", "dc", "tb", "fc", "ws", "as", "cg", "w", "v", "ww", "wv", "gm", "l", "kg", "ml", "insecticide",
    "fungicide", "herbicide", "weedicide", "technical", "min", "ppm",
}

ILLEGAL_SEED = re.compile(
    r"\bht\s*-?\s*bt\b|\bhtbt\b|herbicide[\s-]*tolerant|glyphosate[\s-]*(tolerant|resistant)|round\s*-?\s*up\s*ready|"
    r"\brrf\b|\bbg\s*-?\s*(iii|3)\b|bollgard\s*-?\s*(iii|3)\b|तणनाशक\s*सहनशील|खरपतवार\s*नाशक\s*सहनशील|एचटी\s*बीटी",
    re.IGNORECASE,
)


def _key(name: str) -> str:
    """Spelling-tolerant key: chlorpyriphos ~ chlorpyrifos, sulphur ~ sulfur."""
    key = re.sub(r"[^a-z]", "", name.lower())
    return key.replace("ph", "f").replace("y", "i")


@lru_cache(maxsize=1)
def data() -> dict:
    raw = json.loads(PESTICIDES_FILE.read_text(encoding="utf-8"))
    by_ingredient: dict[str, dict] = {}
    for product in raw["products"]:
        for name in product["ingredients"]:
            entry = by_ingredient.setdefault(_key(name), {"name": name, "cotton": [], "other": 0, "categories": set()})
            entry["categories"].add(product["category"])
            if product["cotton"]:
                entry["cotton"].append(product["product"])
            else:
                entry["other"] += 1
    return {
        "source": raw["source"],
        "ingredients": by_ingredient,
        # A name in both "banned" and "banned_except_export" counts as banned (listed first).
        "banned": {k: b for b in reversed(raw["banned"]) for k in [_key(b["name"])]},
        "restricted": {_key(r["name"]): r for r in raw["restricted"]},
    }


def _best(key: str, table: dict) -> str | None:
    if key in table:
        return key
    best, score = None, 0.0
    for candidate in table:
        ratio = SequenceMatcher(None, key, candidate).ratio()
        if ratio > score:
            best, score = candidate, ratio
    return best if score >= MATCH_CUTOFF else None


def split_ingredients(text: str) -> list[str]:
    """Ingredient names in what the farmer typed: strengths and formulation words removed."""
    names = []
    for part in re.split(r"\+|,|&|\band\b|/", text, flags=re.IGNORECASE):
        words = [w for w in re.findall(r"[A-Za-z][A-Za-z\-]*", part) if w.lower() not in FORMULATION_WORDS]
        if words:
            names.append(" ".join(words))
    return names


def check_ingredient(name: str) -> dict:
    d = data()
    key = _key(name)
    result = {"query": name, "status": "not_found", "name": name}

    banned = _best(key, d["banned"])
    if banned:
        entry = d["banned"][banned]
        return {**result, "status": entry["status"], "name": entry["name"]}

    found = _best(key, d["ingredients"])
    restricted = _best(key, d["restricted"])
    if restricted:
        entry = d["restricted"][restricted]
        result.update(restricted={"note": entry["note"], "affects_cotton": entry["cotton"]}, name=entry["name"])
    if found:
        entry = d["ingredients"][found]
        result.update(
            name=entry["name"],
            status="registered_cotton" if entry["cotton"] else "registered_other_crops",
            cotton_products=sorted(set(entry["cotton"]))[:12],
            categories=sorted(entry["categories"]),
        )
    elif restricted:
        result["status"] = "restricted"
    return result


def _check_words(name: str) -> dict:
    """Check the whole name, then each word ("DDVP Dichlorvos", "Neem Azadirachtin")."""
    result = check_ingredient(name)
    if result["status"] == "not_found":
        for word in (w for w in name.split() if len(w) >= 4):
            found = check_ingredient(word)
            if found["status"] != "not_found":
                return {**found, "query": name}
    return result


def check_pesticide(text: str) -> dict:
    names = split_ingredients(text)
    return {"source": data()["source"], "ingredients": [_check_words(n) for n in names]}


def check_seed(text: str) -> dict:
    match = ILLEGAL_SEED.search(text or "")
    return {"illegal_ht": bool(match), "matched": match.group(0) if match else None}
