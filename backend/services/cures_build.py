"""
Build the chemical part of the cure advice, backend/knowledge/cure_registrations.json,
from the official CIB&RC "Major Uses of Pesticides" (MUP) lists: every
product registered for use on cotton against each problem the symptom check
knows, with the dose and waiting period as printed, and the page.

Only what the current lists register for cotton is kept, and anything on the
banned / refused / withdrawn list is dropped. This matters: the 2014 IPM
package still recommends Triazophos (banned in 2018) and streptocycline
(registered today only for apple, beans and citrus, not cotton).

The MUP tables wrap across lines, so a dose is kept only when the row reads
cleanly as four numbers (active ingredient g/ha, product g or ml/ha, water
L/ha, waiting period days); otherwise the app points to the official page.

Run from backend/ with the PDFs from
https://ppqs.gov.in/divisions/cib-rc/major-uses-of-pesticides (named as in
services/labels_build.SOURCES) in one folder:

    python -m services.cures_build <folder>
"""
import argparse
import json
import re
from pathlib import Path

from services.labels_build import BANNED_FILE, HEADING, LIST_PAGE, SOURCES, ingredients, parse_banned

OUT = Path(__file__).resolve().parents[1] / "knowledge" / "cure_registrations.json"

# Which registered "pest / disease" wording belongs to which symptom-check condition.
CONDITION_TERMS = {
    "jassid_damage": ("jassid", "leafhopper", "leaf hopper"),
    "whitefly_sooty_mould": ("whitefly", "white fly", "whiteflies"),
    "thrips_damage": ("thrips",),
    "bacterial_blight": ("bacterial blight", "bacterial bight", "bacterial leaf blight", "angular leaf spot", "black arm", "blackarm"),
    "grey_mildew": ("grey mildew", "gray mildew"),
    "alternaria_leaf_spot": ("alternaria",),
    "root_rot": ("root rot",),
    "fusarium_wilt": ("fusarium", "fungal wilt"),
}
# Leaf curl virus has no chemical cure: its registrations are those against whitefly, which spreads it.
VECTOR_OF = {"curl_virus": "whitefly_sooty_mould"}

CROPS = (
    "rice", "paddy", "wheat", "chilli", "chillies", "tomato", "potato", "grapes", "grape", "apple", "tea", "groundnut",
    "soybean", "soya", "bhindi", "okra", "brinjal", "cabbage", "cauliflower", "mango", "citrus", "banana", "maize",
    "sugarcane", "onion", "jute", "mustard", "black gram", "green gram", "red gram", "bengal gram", "chickpea",
    "pigeon pea", "cumin", "coffee", "cardamom", "sunflower", "safflower", "sesamum", "castor", "pea", "cucumber",
    "watermelon", "tapioca", "tobacco", "lemon", "pomegranate", "coriander", "garlic", "ginger", "turmeric", "sorghum",
    "jowar", "bajra", "ragi", "corn", "beans", "cowpea", "lentil", "arhar", "mung", "urd", "gram", "guava", "ber",
    "papaya", "rose", "ornamental", "barley", "pearl millet", "black pepper", "cumin", "fennel", "rubber", "coconut",
    "areca", "peach", "plum", "pear", "litchi", "sapota", "melon", "gherkin", "capsicum", "pigeonpea", "soyabean",
)
NUMBER = re.compile(r"\d+(?:\.\d+)?(?:\s*[-–]\s*\d+(?:\.\d+)?)?")
MAX_BLOCK_LINES = 8


def _pages(path: Path) -> list[list[str]]:
    from pypdf import PdfReader

    return [[l.strip() for l in (p.extract_text() or "").splitlines() if l.strip()] for p in PdfReader(path).pages]


def _starts_crop(line: str) -> bool:
    low = line.lower()
    return any(low.startswith(crop + " ") or low == crop for crop in CROPS)


def _dose(text: str) -> dict | None:
    """The four MUP columns, when the row reads cleanly; else None."""
    after_words = re.split(r"[A-Za-z)\]]\s+(?=\d)", text, maxsplit=1)
    numbers = NUMBER.findall(after_words[-1]) if len(after_words) > 1 else []
    if len(numbers) != 4 or re.search(r"[a-zA-Z]{3,}", after_words[-1]):
        return None
    ai, product, water, days = (n.replace(" ", "") for n in numbers)
    return {"ai_g_per_ha": ai, "product_per_ha": product, "water_l_per_ha": water, "waiting_days": days}


def parse(path: Path, category: str) -> list[dict]:
    rows, product = [], None
    for page_no, lines in enumerate(_pages(path), start=1):
        i = 0
        while i < len(lines):
            line = lines[i]
            if HEADING.match(line) and not _starts_crop(line) and len(line) < 120 and re.search(r"\d", line):
                product = line
                i += 1
                continue
            if product and re.match(r"^cotton\b", line, re.IGNORECASE):
                block = [line]
                j = i + 1
                while j < len(lines) and len(block) < MAX_BLOCK_LINES:
                    nxt = lines[j]
                    if _starts_crop(nxt) or (HEADING.match(nxt) and re.search(r"\d", nxt) and len(nxt) < 120):
                        break
                    block.append(nxt)
                    j += 1
                text = " ".join(block)
                first = re.sub(r"^cotton\b[\s:,-]*", "", line, flags=re.IGNORECASE)
                target = re.split(r"\s\d", first, maxsplit=1)[0].strip(" ,")
                rows.append({
                    "product": product, "ingredients": ingredients(product), "category": category,
                    "target": target, "text": text, "dose": _dose(first), "page": page_no,
                })
                i = j
                continue
            i += 1
    return rows


def main():
    parser = argparse.ArgumentParser(description="Build knowledge/cure_registrations.json from the CIB&RC MUP PDFs.")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--updated", default="30.09.2026")
    args = parser.parse_args()

    banned = {re.sub(r"[^a-z]", "", b["name"].lower()) for b in parse_banned(args.folder / BANNED_FILE)}
    by_condition: dict[str, list[dict]] = {c: [] for c in CONDITION_TERMS}
    dropped = 0
    for category, filename in SOURCES.items():
        for row in parse(args.folder / filename, category):
            if any(re.sub(r"[^a-z]", "", n.lower()) in banned for n in row["ingredients"]):
                dropped += 1
                continue
            low = row["text"].lower()
            for condition, terms in CONDITION_TERMS.items():
                if any(term in low for term in terms):
                    by_condition[condition].append({**row, "source_file": filename})

    for condition, rows in by_condition.items():
        print(f"  {condition:22} {len(rows):3} registrations, {sum(1 for r in rows if r['dose'])} with a clean dose")
    print(f"  dropped {dropped} rows with banned ingredients")

    OUT.write_text(json.dumps({
        "source": {"title": "CIB&RC Major Uses of Pesticides (registered under the Insecticides Act, 1968)", "url": LIST_PAGE, "updated": args.updated},
        "vector_of": VECTOR_OF,
        "conditions": by_condition,
    }, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
