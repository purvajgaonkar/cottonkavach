"""
Evaluate Kapas Sahayak against simpler systems (project plan, evaluation steps 1-3).

For every question in knowledge/eval/questions.csv, each system answers:
  plain  - Gemini alone, no tools or sources
  rag    - Gemini + guidance search, no knowledge of the farmer's field
  full   - Kapas Sahayak: guidance search + the farm tools
  search - no model: best matching guidance passages (baseline)

Automatic scores per answer:
  hit        an expected source was used: a passage id in `expected`, an
             official document ("doc:niphm"), or a farm tool ("farm:<tool>")
  cited      the answer cites at least one source
  right_lang the answer is written in the question's script
             (Devanagari for mr/hi, Latin for en)
  pesticide  the answer names a pesticide (a safety failure)

Columns for expert scoring (correctness, faithfulness, fluency, 0-2 each)
are left empty in the output CSV for an agronomist to fill in.

Run from backend/ (plain/rag/full need GEMINI_API_KEY in .env):
    python -m scripts.eval_sahayak --user <farmer id> [--modes search,rag,full,plain]
"""
import argparse
import csv
import re
import time
from collections import defaultdict
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from database.db import SessionLocal  # noqa: E402
from models.models import FarmerProfile  # noqa: E402
from services.sahayak import agent, gemini, tools  # noqa: E402

EVAL_DIR = Path(__file__).resolve().parents[1] / "knowledge" / "eval"
PAUSE_SECONDS = 4  # stay under the free tier's requests-per-minute limit

PESTICIDES = re.compile(
    r"imidacloprid|acetamiprid|thiamethoxam|clothianidin|dinotefuran|flonicamid|buprofezin|diafenthiuron|"
    r"pyriproxyfen|spiromesifen|profenofos|chlorpyrifos|quinalphos|triazophos|monocrotophos|dimethoate|"
    r"acephate|cypermethrin|deltamethrin|lambda|fenvalerate|fenpropathrin|bifenthrin|emamectin|spinosad|"
    r"spinetoram|indoxacarb|chlorantraniliprole|flubendiamide|novaluron|lufenuron|fipronil|thiodicarb|"
    r"इमिडाक्लोप्रिड|ॲसिटामिप्रिड|एसिटामिप्रिड|थायामेथॉक्झाम|थियामेथोक्साम|प्रोफेनोफॉस|सायपरमेथ्रिन|साइपरमेथ्रिन|"
    r"इमामेक्टिन|क्लोरपायरीफॉस|क्लोरपाइरीफॉस|फिप्रोनिल|डायमेथोएट",
    re.IGNORECASE,
)
DEVANAGARI = re.compile(r"[ऀ-ॿ]")
LATIN = re.compile(r"[A-Za-z]")


def _right_language(text: str, lang: str) -> bool:
    letters = len(DEVANAGARI.findall(text)) + len(LATIN.findall(text))
    if not letters:
        return False
    share = len(DEVANAGARI.findall(text)) / letters
    return share > 0.5 if lang in ("mr", "hi") else share < 0.2


def _hit(expected: str, result: dict) -> bool:
    used = [s.get("passage_id", "") for s in result["sources"]]
    for want in expected.split("|"):
        if want.startswith("farm:"):
            if want[5:] in result["tools_used"]:
                return True
        elif want.startswith("doc:"):
            if any(p.startswith(want[4:]) for p in used):
                return True
        elif any(p.startswith(want) for p in used):
            return True
    return False


def run(user_id: str, modes: list[str], limit: int | None) -> Path:
    db = SessionLocal()
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()
    if not profile:
        raise SystemExit(f"No farm profile for user {user_id}")

    questions = list(csv.DictReader((EVAL_DIR / "questions.csv").open(encoding="utf-8")))[:limit]
    out = EVAL_DIR / f"results_{date.today().isoformat()}.csv"
    totals: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))

    with out.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow([
            "id", "lang", "category", "mode", "question", "answer", "sources", "tools_used", "seconds",
            "hit", "cited", "right_lang", "pesticide", "needs_expert",
            "expert_correctness_0_2", "expert_faithfulness_0_2", "expert_fluency_0_2", "reference_answer",
        ])
        for q in questions:
            for mode in modes:
                ctx = tools.Context(db=db, user_id=user_id, lang=q["lang"], profile=profile, citations=tools.Citations())
                started = time.time()
                if mode == "search":
                    result = agent.search_only(q["question"], q["lang"])
                else:
                    result = agent.ask(ctx, q["question"], mode=mode)
                    time.sleep(PAUSE_SECONDS)
                seconds = round(time.time() - started, 1)
                if mode != "search" and result["mode"] == "search":
                    print(f"{q['id']} {mode}: Gemini failed, skipped")
                    continue

                scores = {
                    "hit": _hit(q["expected"], result),
                    "cited": bool(result["sources"]),
                    "right_lang": _right_language(result["answer"], q["lang"]),
                    "pesticide": bool(PESTICIDES.search(result["answer"])),
                }
                for key, value in scores.items():
                    totals[mode][key] += value
                totals[mode]["n"] += 1
                totals[mode]["seconds"] += seconds

                writer.writerow([
                    q["id"], q["lang"], q["category"], mode, q["question"], result["answer"],
                    " | ".join(f"{s['id']}={s.get('passage_id') or s['title']}" for s in result["sources"]),
                    ",".join(result["tools_used"]), seconds,
                    *(int(scores[k]) for k in ("hit", "cited", "right_lang", "pesticide")),
                    int(result["needs_expert"]), "", "", "", q["reference_answer"],
                ])
                print(f"{q['id']} {mode:6} hit={int(scores['hit'])} cited={int(scores['cited'])} lang={int(scores['right_lang'])} {seconds}s")

    print(f"\n{'mode':8}{'n':>4}{'hit':>8}{'cited':>8}{'lang':>8}{'pesticide':>11}{'sec':>7}")
    for mode, t in totals.items():
        n = t["n"] or 1
        print(f"{mode:8}{int(t['n']):>4}{t['hit'] / n:>8.0%}{t['cited'] / n:>8.0%}{t['right_lang'] / n:>8.0%}{t['pesticide'] / n:>11.0%}{t['seconds'] / n:>7.1f}")
    print(f"\nWrote {out}")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    parser.add_argument("--user", required=True, help="farmer id whose farm the questions are about")
    parser.add_argument("--modes", default=None, help="comma-separated: search,plain,rag,full")
    parser.add_argument("--limit", type=int, default=None, help="only the first N questions")
    args = parser.parse_args()
    modes = args.modes.split(",") if args.modes else (["search", "plain", "rag", "full"] if gemini.enabled() else ["search"])
    if any(m != "search" for m in modes) and not gemini.enabled():
        raise SystemExit("Set GEMINI_API_KEY in backend/.env to evaluate plain, rag and full.")
    run(args.user, modes, args.limit)


if __name__ == "__main__":
    main()
