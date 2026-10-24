"""
Turn the farmer's own words ("पाने वर गुंडाळली आहेत, खाली पांढऱ्या माश्या")
into symptom answers for the symptom check.

With GEMINI_API_KEY set, Gemini reads the description and marks only the
symptoms it clearly mentions (present or absent). Without a key, or if
Gemini fails, a keyword list in English, Marathi and Hindi does the same,
more crudely (presence only). The method used is returned, so results and
the evaluation can tell them apart.
"""
import json
import re

from services import symptom_check
from services.sahayak import gemini

# Whole words only: "पानाखाली" (under the leaf) must not read as "ना" (no).
NEGATIONS = {"no", "not", "nahi", "nahin", "never", "नाही", "नाहीत", "नसते", "नव्हे", "नहीं", "नही", "नको", "मत"}

PROMPT = """You read a cotton farmer's description of a crop problem (in Marathi, Hindi or English) and mark which symptoms it mentions.

Symptoms (id: meaning):
{features}

Rules:
- Mark a symptom only if the description clearly says it is present ("yes") or clearly says it is absent ("no").
- Do not guess. Leave out anything not mentioned.
- Answer with JSON only: {{"symptoms": {{"<id>": "yes" | "no"}}}}"""


def by_keywords(text: str) -> dict[str, str]:
    """Symptoms whose keywords appear in the text, in a clause without a negation word."""
    found = {}
    clauses = re.split(r"[.,;!?।\n]| आणि | और | and | but | पण | पर ", text.lower())
    for fid, feature in symptom_check.table()["features"].items():
        words = [w.lower() for words in feature["keywords"].values() for w in words]
        for clause in clauses:
            if any(w in clause for w in words):
                negated = any(token in NEGATIONS for token in re.split(r"[\s\-]+", clause))
                found[fid] = "no" if negated else "yes"
                break
    return found


def by_gemini(text: str) -> dict[str, str]:
    features = "\n".join(f"- {fid}: {f['en']}" for fid, f in symptom_check.table()["features"].items())
    content = gemini.generate(
        PROMPT.format(features=features),
        [{"role": "user", "parts": [{"text": text}]}],
        json_output=True,
    )
    raw = "".join(part.get("text", "") for part in content["parts"] if not part.get("thought"))
    data = json.loads(raw)
    symptoms = data.get("symptoms", data) if isinstance(data, dict) else {}
    known = symptom_check.table()["features"]
    return {fid: answer for fid, answer in symptoms.items() if fid in known and answer in ("yes", "no")}


def extract(text: str) -> tuple[dict[str, str], str]:
    """(symptom answers, method) where method is "ai" or "keywords"."""
    text = (text or "").strip()
    if not text:
        return {}, "none"
    if gemini.enabled():
        try:
            return by_gemini(text), "ai"
        except (gemini.GeminiError, ValueError, KeyError) as exc:
            print(f"WARNING: symptom extraction fell back to keywords: {exc}")
    return by_keywords(text), "keywords"
