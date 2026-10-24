"""
Evaluate photo-only vs. description-only vs. both together (step 4).

1. Field evaluation (the real one): every scan a KVK expert has answered with
   one of the symptom-check conditions is a labelled case. For each, compare
   CottonNet's answer, the farmer's symptom check (if they did one) and the
   combined verdict with the expert's label.

2. Semi-synthetic benchmark (runs today, before field labels exist): the 22
   outside photos in knowledge/eval/external_photos (labels from their file
   names: bb, cv, fw, h, vw, pw = powdery/grey mildew) go through the real
   CottonNet. A simulated farmer who has the true problem then describes it
   (a short description in Marathi, Hindi or English), and answers the
   follow-up questions truthfully: "yes" to the symptoms the IPM package lists
   for that problem (weight >= 1.5 in knowledge/symptoms.json), "no" to the
   rest. The description side is therefore near-ideal by construction; what
   the benchmark measures is how the combination handles the photo model's
   errors, e.g. whether wrong photo answers are caught and sent to the expert.

Run from backend/:
    python -m scripts.eval_second_opinion            # both parts
    python -m scripts.eval_second_opinion --field    # field cases only
Writes knowledge/eval/second_opinion_<part>_<date>.csv and prints the summary.
"""
import argparse
import csv
import json
import os
import random
from collections import Counter
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from services import disease_detection, second_opinion, symptom_check, symptom_extract  # noqa: E402

EVAL_DIR = Path(__file__).resolve().parents[1] / "knowledge" / "eval"
PHOTO_DIR = EVAL_DIR / "external_photos"
PREFIX = {"bb": "bacterial_blight", "cv": "curl_virus", "fw": "fusarium_wilt", "h": "healthy", "vw": "verticillium_wilt", "pw": "grey_mildew"}
TRUE_SYMPTOM_WEIGHT = 1.5
NOISY_ERROR_RATE = 0.2
NOISY_REPEATS = 5

# What a farmer with each problem might say first (written from the IPM package's symptom pages).
DESCRIPTIONS = {
    "bacterial_blight": {
        "mr": "पानांवर कोनात्मक, पाणथळ ठिपके आहेत आणि शिरांच्या कडेने काळ्या रेषा दिसतात",
        "hi": "पत्तियों पर कोणदार, पानी जैसे धब्बे हैं और नसों के साथ काली रेखाएँ हैं",
        "en": "angular water-soaked spots on the leaves, dark lines along the veins",
    },
    "curl_virus": {
        "mr": "पाने वरच्या बाजूला गुंडाळली आहेत, शिरा जाड झाल्या आणि पानाखाली पांढऱ्या माश्या आहेत",
        "hi": "पत्तियाँ ऊपर की ओर मुड़ रही हैं, नसें मोटी हो गई हैं और नीचे सफ़ेद मक्खियाँ हैं",
        "en": "leaves curling up, thick veins, small white flies under the leaves",
    },
    "fusarium_wilt": {
        "mr": "झाड मलूल होत आहे, आधी खालची पाने पिवळी झाली, शिरांमधे पिवळे चट्टे",
        "hi": "पौधा मुरझा रहा है, पहले नीचे की पत्तियाँ पीली हुईं, नसों के बीच पीले धब्बे",
        "en": "plant wilting, lower leaves turned yellow first, yellow patches between veins",
    },
    "verticillium_wilt": {
        "mr": "शिरांमधे वाघाच्या पट्ट्यांसारखे पट्टे, झाड मलूल, अलीकडे थंडी आहे",
        "hi": "नसों के बीच बाघ की धारियों जैसी धारियाँ, पौधा मुरझा रहा है, हाल में ठंड है",
        "en": "tiger stripes between the veins, plant wilting, cold nights lately",
    },
    "grey_mildew": {
        "mr": "पानाखाली पांढरी भुकटी आहे, आधी खालची पाने खराब झाली",
        "hi": "पत्तियों के नीचे सफ़ेद पाउडर है, नीचे की पत्तियाँ पहले खराब हुईं",
        "en": "white powder under the leaves, started on the lower leaves",
    },
    "healthy": {
        "mr": "पीक ठीक दिसते, फक्त खात्री करायची आहे",
        "hi": "फ़सल ठीक दिखती है, बस पक्का करना है",
        "en": "the crop looks fine, I just want to check",
    },
}
LANGS = ("mr", "hi", "en")


def truth_symptoms(condition: str) -> set[str]:
    if condition == "healthy":
        return set()
    weights = symptom_check.table()["conditions"][condition]["features"]
    return {f for f, w in weights.items() if w >= TRUE_SYMPTOM_WEIGHT}


def simulate_check(condition: str, lang: str, error_rate: float = 0.0, rng=None) -> tuple[dict, str, int]:
    """
    Description + answers -> (finished assess() result, extraction method, questions asked).
    With error_rate > 0 the simulated farmer gives the wrong yes/no that often.
    """
    truth = truth_symptoms(condition)
    answers, method = symptom_extract.extract(DESCRIPTIONS[condition][lang])
    asked = 0
    while True:
        result = symptom_check.assess(answers, lang, asked)
        if result["done"]:
            return result, method, asked
        feature = result["question"]["feature"]
        honest = feature in truth
        if error_rate and rng.random() < error_rate:
            honest = not honest
        answers[feature] = "yes" if honest else "no"
        asked += 1


def description_alone(condition: str, lang: str) -> bool:
    """Is the description by itself (no follow-up questions) enough?"""
    answers, _ = symptom_extract.extract(DESCRIPTIONS[condition][lang])
    return description_correct(symptom_check.assess(answers, lang, symptom_check.MAX_QUESTIONS), condition)


def description_correct(result: dict, condition: str) -> bool:
    top = result["ranking"][0] if result["ranking"] else None
    if condition == "healthy":
        return result["no_clear_match"]
    return bool(top) and top["condition"] == condition and top["level"] != "unlikely"


def summarise(rows: list[dict], title: str) -> list[str]:
    n = len(rows)
    if not n:
        return [f"## {title}", "", "No cases yet."]
    photo_ok = sum(r["photo_correct"] for r in rows)
    desc_ok = sum(r["description_correct"] for r in rows)
    verdicts = Counter(r["verdict"] for r in rows)
    agreed = [r for r in rows if r["verdict"] == "agree"]
    agree_ok = sum(r["photo_correct"] for r in agreed)
    photo_wrong = [r for r in rows if not r["photo_correct"]]
    caught = sum(r["needs_expert"] for r in photo_wrong)
    photo_right = [r for r in rows if r["photo_correct"]]
    confirmed = sum(not r["needs_expert"] for r in photo_right)
    final_wrong = sum(1 for r in rows if not r["photo_correct"] and not r["needs_expert"])
    lines = [
        f"## {title}",
        "",
        f"Cases: {n}",
        "",
        "| Measure | Result |",
        "|---|---|",
        f"| Photo only (CottonNet) correct | {photo_ok}/{n} ({photo_ok / n:.0%}) |",
        f"| Description only correct | {desc_ok}/{n} ({desc_ok / n:.0%}) |",
        f"| Photo and description agree | {len(agreed)}/{n} — of these correct: {agree_ok}/{len(agreed) or 1} |",
        f"| Wrong photo answers caught (sent to expert) | {caught}/{len(photo_wrong)} |",
        f"| Right photo answers confirmed without expert | {confirmed}/{len(photo_right)} |",
        f"| Wrong answer given to the farmer without an expert | {final_wrong}/{n} |",
        "",
        "Verdicts: " + ", ".join(f"{k} {v}" for k, v in verdicts.most_common()),
    ]
    return lines


def run_benchmark() -> tuple[list[dict], list[str]]:
    with_model = os.getenv("USE_MOCK_MODEL", "false").lower() != "true"
    if not with_model:
        raise SystemExit("Set USE_MOCK_MODEL=false: the benchmark needs the real CottonNet.")
    disease_detection.load_models()
    rows, skipped = [], []
    photos = sorted(p for p in PHOTO_DIR.iterdir() if p.is_file())
    for i, path in enumerate(photos):
        prefix = "".join(c for c in path.stem if c.isalpha())
        condition = PREFIX.get(prefix)
        if not condition:
            continue
        try:
            photo = disease_detection.predict(path.read_bytes())
        except ValueError:
            skipped.append(path.name)
            continue
        lang = LANGS[i % len(LANGS)]
        result, method, asked = simulate_check(condition, lang)
        combined = second_opinion.combine(photo, result)
        top = result["ranking"][0] if result["ranking"] else None
        rows.append({
            "photo": path.name, "truth": condition, "language": lang,
            "photo_answer": photo["prediction"], "photo_confidence": round(photo["confidence"], 3),
            "photo_correct": photo["prediction"] == condition,
            "description_answer": top["condition"] if top else "no_clear_match",
            "description_level": top["level"] if top else "",
            "description_correct": description_correct(result, condition),
            "questions": asked, "extracted_by": method,
            "verdict": combined["verdict"], "combined_confidence": combined["confidence"],
            "needs_expert": combined["needs_expert"], "_top": photo["top"],
        })
    lines = summarise(rows, "Semi-synthetic benchmark: 22 outside photos + simulated farmer")

    # Harder: the description alone, and a farmer who answers 20 % of questions wrongly.
    alone = sum(description_alone(r["truth"], r["language"]) for r in rows)
    lines += ["", f"Description alone, before any follow-up question: {alone}/{len(rows)} correct.", ""]
    rng = random.Random(42)
    noisy = []
    for _ in range(NOISY_REPEATS):
        for r in rows:
            result, _, _ = simulate_check(r["truth"], r["language"], NOISY_ERROR_RATE, rng)
            photo = {"prediction": r["photo_answer"], "confidence": r["photo_confidence"], "top": r["_top"]}
            combined = second_opinion.combine(photo, result)
            noisy.append({**r, "description_correct": description_correct(result, r["truth"]),
                          "verdict": combined["verdict"], "needs_expert": combined["needs_expert"]})
    lines += summarise(noisy, f"Same, with a farmer who answers {NOISY_ERROR_RATE:.0%} of questions wrongly ({NOISY_REPEATS} runs)")
    for r in rows:
        r.pop("_top")
    if skipped:
        lines.append(f"\nPhotos the app could not open (skipped): {', '.join(skipped)}")
    by_truth = Counter((r["truth"], r["verdict"]) for r in rows)
    lines += ["", "| True problem | Photos | Photo correct | Verdicts |", "|---|---|---|---|"]
    for condition in PREFIX.values():
        subset = [r for r in rows if r["truth"] == condition]
        if subset:
            verdicts = ", ".join(f"{v} {c}" for (t, v), c in sorted(by_truth.items()) if t == condition)
            lines.append(f"| {condition} | {len(subset)} | {sum(r['photo_correct'] for r in subset)} | {verdicts} |")
    return rows, lines


def run_field() -> tuple[list[dict], list[str]]:
    from database.db import Base, SessionLocal, engine
    from database.migrate import add_missing_columns
    from models.models import ExpertQuery, Scan, SymptomCheck

    # Same upgrade the app runs at start-up, in case the database predates these tables.
    Base.metadata.create_all(bind=engine)
    add_missing_columns(engine, Base)
    db = SessionLocal()
    conditions = set(symptom_check.table()["conditions"]) | {"healthy"}
    rows = []
    for query in db.query(ExpertQuery).filter(ExpertQuery.status == "answered").all():
        if query.expert_label not in conditions:
            continue
        scan = db.query(Scan).filter(Scan.id == query.scan_id).first()
        check = db.query(SymptomCheck).filter(SymptomCheck.id == query.symptom_check_id).first() if query.symptom_check_id else None
        if not scan:
            continue
        ranking = json.loads(check.ranking_json) if check else []
        result = {"ranking": ranking, "no_clear_match": not ranking or ranking[0]["level"] == "unlikely", "done": True}
        photo = {"prediction": scan.prediction, "confidence": scan.confidence or 0.0, "top": json.loads(scan.top_json or "[]")}
        combined = second_opinion.combine(photo, result) if check else {"verdict": "no_description", "confidence": "", "needs_expert": True}
        rows.append({
            "scan": scan.id, "truth": query.expert_label, "photo_answer": scan.prediction,
            "photo_correct": scan.prediction == query.expert_label,
            "description_answer": ranking[0]["condition"] if ranking else "no_clear_match",
            "description_correct": bool(check) and description_correct(result, query.expert_label),
            "verdict": combined["verdict"], "needs_expert": combined["needs_expert"],
        })
    db.close()
    return rows, summarise(rows, "Field evaluation: scans labelled by a KVK expert")


def write(rows: list[dict], name: str) -> Path | None:
    if not rows:
        return None
    path = EVAL_DIR / f"second_opinion_{name}_{date.today().isoformat()}.csv"
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return path


def main():
    parser = argparse.ArgumentParser(description="Photo vs. description vs. both together.")
    parser.add_argument("--field", action="store_true", help="only the expert-labelled field cases")
    args = parser.parse_args()

    report = ["# Second-opinion evaluation", "", f"Run on {date.today().isoformat()}.", ""]
    rows, lines = run_field()
    report += lines + [""]
    if (path := write(rows, "field")):
        report.append(f"Details: {path.name}\n")
    if not args.field:
        rows, lines = run_benchmark()
        report += lines + [""]
        if (path := write(rows, "benchmark")):
            report.append(f"Details: {path.name}")
    text = "\n".join(report)
    print(text)
    (EVAL_DIR / "second_opinion_report.md").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
