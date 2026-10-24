"""
Symptom check: the farmer describes the problem (by voice or text), answers a
few yes/no questions, and gets the likely causes with reasons and sources.

It is a second opinion next to the photo model, not a diagnosis:
  - symptoms and their weights come from knowledge/symptoms.json, taken from
    the Govt. of India IPM Package for Cotton (pages cited per condition);
  - it covers 11 conditions, including look-alikes the photo model cannot
    see (grey mildew, Alternaria, root rot, jassid / thrips / whitefly
    damage, leaf reddening);
  - results are "strong match / possible / unlikely" with the matching
    symptoms, never a made-up percentage;
  - no cure is given (treatment advice is a later, separately gated step).

Scoring: each condition adds the weight of every symptom answered "yes" and,
for its tell-tale symptoms (weight >= 2.5), subtracts half the weight when
answered "no". The next question is the unanswered symptom that best
separates the current top candidates.
"""
import json
import math
from functools import lru_cache
from pathlib import Path

SYMPTOMS_FILE = Path(__file__).resolve().parents[1] / "knowledge" / "symptoms.json"

KEY_WEIGHT = 2.5        # a key symptom: answering "no" counts against
TELLTALE_WEIGHT = 3.0   # a symptom that points to one condition
NO_FACTOR = 0.5
STRONG_SCORE = 6.0
STRONG_MARGIN = 2.5
POSSIBLE_SCORE = 2.5
MAX_QUESTIONS = 8
TOP_CANDIDATES = 3

ANSWERS = ("yes", "no", "unsure")


@lru_cache(maxsize=1)
def table() -> dict:
    return json.loads(SYMPTOMS_FILE.read_text(encoding="utf-8"))


def _text(entry: dict, lang: str) -> str:
    return entry.get(lang) or entry["en"]


def score(answers: dict[str, str]) -> list[dict]:
    """Every condition with its score and the symptoms that matched, best first."""
    results = []
    for cid, condition in table()["conditions"].items():
        total, matched, against = 0.0, [], []
        for fid, weight in condition["features"].items():
            answer = answers.get(fid)
            if answer == "yes":
                total += weight
                (matched if weight > 0 else against).append(fid)
            elif answer == "no" and weight >= KEY_WEIGHT:
                total -= weight * NO_FACTOR
                against.append(fid)
        results.append({"condition": cid, "score": round(total, 2), "matched": matched, "against": against})
    results.sort(key=lambda r: r["score"], reverse=True)
    return results


def _has_telltale(result: dict) -> bool:
    weights = table()["conditions"][result["condition"]]["features"]
    return any(weights[f] >= TELLTALE_WEIGHT for f in result["matched"])


def _level(result: dict, runner_up: float) -> str:
    # "Strong" needs a clear lead and at least one tell-tale symptom, not just common ones.
    if result["score"] >= STRONG_SCORE and result["score"] - runner_up >= STRONG_MARGIN and _has_telltale(result):
        return "strong"
    if result["score"] >= POSSIBLE_SCORE:
        return "possible"
    return "unlikely"


def next_question(answers: dict[str, str], ranked: list[dict], group: str | None = None) -> str | None:
    """The unanswered symptom that best separates the leading conditions, or None when done."""
    top = ranked[:TOP_CANDIDATES]
    runner_up = top[1]["score"] if len(top) > 1 else 0.0
    if top and _level(top[0], runner_up) == "strong":
        return None

    conditions = table()["conditions"]
    leading = [r for r in top if r["score"] > 0]
    if not leading and group in table()["groups"]:
        # The farmer picked what they see most ("leaves curling"): start with those conditions.
        leading = [{"condition": c, "score": 0.0} for c in table()["groups"][group]["conditions"]]
    if not leading:
        # Nothing found yet: check each condition's tell-tale sign in turn
        # (white powder? ring spots? insects? red leaves?), skipping conditions
        # whose sign the farmer has already said "no" to.
        signs = []
        for condition in conditions.values():
            weights = condition["features"]
            sign = max(weights, key=weights.get)
            if answers.get(sign) != "no":
                signs.append((weights[sign], sign))
        unanswered = sorted((w, f) for w, f in signs if f not in answers)
        return unanswered[-1][1] if unanswered else None
    # Weight each candidate by how likely it looks, so the questions focus on
    # confirming or ruling out the leader rather than long shots.
    likelihood = [math.exp(r["score"]) for r in leading]
    total = sum(likelihood)
    shares = [w / total for w in likelihood]

    best, best_value = None, 0.0
    for fid in table()["features"]:
        if fid in answers:
            continue
        weights = [conditions[r["condition"]]["features"].get(fid, 0) for r in leading]
        mean = sum(s * w for s, w in zip(shares, weights))
        # How much the answer would move the leading conditions apart, plus how
        # strongly it bears on the leader itself.
        value = sum(s * abs(w - mean) for s, w in zip(shares, weights)) + shares[0] * abs(weights[0]) * 0.5
        if value > best_value:
            best, best_value = fid, value
    return best if best_value >= 0.5 else None


def groups(lang: str = "en") -> list[dict]:
    """The "what do you see most?" choices for starting without a description."""
    return [{"id": gid, "icon": g["icon"], "text": _text(g, lang)} for gid, g in table()["groups"].items()]


def assess(answers: dict[str, str], lang: str = "en", questions_asked: int = 0, group: str | None = None) -> dict:
    """Ranking with reasons and sources, and the next question (None when finished)."""
    answers = {f: a for f, a in answers.items() if f in table()["features"] and a in ANSWERS}
    ranked = score(answers)
    data = table()
    features, conditions = data["features"], data["conditions"]

    shown = []
    for i, result in enumerate(ranked[:TOP_CANDIDATES]):
        runner_up = ranked[i + 1]["score"] if i + 1 < len(ranked) else 0.0
        level = _level(result, runner_up)
        if result["score"] <= 0 or (level == "unlikely" and shown):
            continue
        condition = conditions[result["condition"]]
        shown.append({
            "condition": result["condition"],
            "kind": condition["kind"],
            "name": _text(condition["name"], lang),
            "level": level,
            "score": result["score"],
            "reasons": [_text(features[f]["fact"], lang) for f in result["matched"]],
            "against": [_text(features[f]["fact"], lang) for f in result["against"]],
            "next_steps": _text(data["next"][result["condition"]], lang),
            "sources": [{**data["source"], "page": page} for page in condition["pages"]],
        })

    question = None if questions_asked >= MAX_QUESTIONS else next_question(answers, ranked, group)
    return {
        "ranking": shown,
        "question": {"feature": question, "text": _text(features[question], lang)} if question else None,
        "done": question is None,
        "no_clear_match": not shown or shown[0]["level"] == "unlikely",
    }
