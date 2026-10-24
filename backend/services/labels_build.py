"""
Build the pesticide registration data for the label check (USP 6),
backend/knowledge/pesticides.json, from the official CIB&RC lists:

  - "Major Uses of Pesticides" (MUP): every registered product and the crops
    and pests it is registered for (insecticides, fungicides, herbicides,
    plant growth regulators, bio-insecticides, bio-fungicides);
  - "Pesticides banned, refused registration and restricted in use".

Download the current PDFs from https://ppqs.gov.in/divisions/cib-rc/major-uses-of-pesticides
into one folder, name them as in SOURCES below, and run from backend/:

    python -m services.labels_build <folder> [--updated 30.09.2026]

Doses and waiting periods are not kept: the app checks registration, it
does not recommend products or doses.
"""
import argparse
import json
import re
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "knowledge" / "pesticides.json"
LIST_PAGE = "https://ppqs.gov.in/divisions/cib-rc/major-uses-of-pesticides"

SOURCES = {
    "insecticide": "mup_insecticides.pdf",
    "fungicide": "mup_fungicides.pdf",
    "herbicide": "mup_herbicides.pdf",
    "growth_regulator": "mup_pgr.pdf",
    "bio_insecticide": "mup_bio_insecticides.pdf",
    "bio_fungicide": "mup_bio_fungicides.pdf",
}
BANNED_FILE = "banned_restricted.pdf"

FORMULATION = (
    r"(EC|SC|SP|SL|WP|WG|WDG|DF|SG|GR|G|CS|OD|FS|ZC|DP|EW|ME|SE|ZW|DC|TB|FC|WS|GB|RB|AS|CG|WSG|DS|LS|"
    r"Granules?|Dust|Powder|Liquid|Paste|Tablets?|Bait|Gel)"
)
# A product heading: "Acephate 75 % SP", "Acetamiprid 25% + Bifenthrin 25 % WG".
HEADING = re.compile(
    r"^([A-Z][A-Za-z0-9\-\(\)\.,'’ /]*?[A-Za-z\)])\s*\d+(\.\d+)?\s*%?\s*(w/w|w/v|%)?.*?\b" + FORMULATION + r"\b",
    re.IGNORECASE,
)
CROP_WORDS = ("cotton", "rice", "paddy")
# Misspellings in the official banned list.
TYPOS = {"Endosulfron": "Endosulfan", "Dichlorovos": "Dichlorvos"}

# Section III of the banned list, restricted uses, summarised from the official
# text (updated 31.07.2026). `cotton`: the restriction affects use on cotton.
RESTRICTED = [
    ("Aluminium Phosphide", False, "Fumigation only by government or approved pest control operators (except small tablets)."),
    ("Captafol", True, "Not as a foliar spray; only as a seed dresser."),
    ("Carbofuran", True, "Only Carbofuran 3% encapsulated granule (CG) may be used; other formulations stopped."),
    ("Chlorpyriphos", False, "Banned on ber, citrus and tobacco."),
    ("Cypermethrin", False, "3% smoke generator only through pest control operators."),
    ("Dazomet", False, "Not permitted on tea."),
    ("DDT", True, "Use in agriculture withdrawn."),
    ("Dimethoate", False, "Banned on fruits and vegetables eaten raw."),
    ("Fenitrothion", True, "Banned in agriculture except locust control."),
    ("Malathion", False, "Banned on sorghum, pea, soybean, castor, sunflower, some vegetables, apple, mango and grape."),
    ("Mancozeb", False, "Banned on guava, jowar and tapioca."),
    ("Methyl Bromide", False, "Only by government or approved pest control operators."),
    ("Monocrotophos", True, "Banned on vegetables. Monocrotophos 36% SL is discontinued; existing stock only until expiry."),
    ("Oxyfluorfen", False, "Banned on potato and groundnut."),
    ("Quinalphos", False, "Banned on jute, cardamom and sorghum."),
    ("Trifluralin", True, "Banned for all uses except in wheat."),
]


def _pdf_lines(path: Path) -> list[str]:
    from pypdf import PdfReader

    text = "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    return [line.strip() for line in text.splitlines() if line.strip()]


def ingredients(heading: str) -> list[str]:
    """Active ingredients in a product heading, without strengths or formulation."""
    names = []
    for part in heading.split("+"):
        name = re.split(r"\s*\d", part.strip(), maxsplit=1)[0].strip(" ,-(")
        if name:
            names.append(name)
    return names


def parse_mup(path: Path, category: str) -> list[dict]:
    products, current = [], None
    for line in _pdf_lines(path):
        is_heading = (
            HEADING.match(line)
            and not line.lower().startswith(CROP_WORDS)
            and len(line) < 120
            and re.search(r"\d", line)
        )
        if is_heading:
            current = {"product": line, "category": category, "ingredients": ingredients(line), "cotton": False}
            products.append(current)
        elif current is not None and re.match(r"^cotton\b", line, re.IGNORECASE):
            # Pest names wrap across the PDF's table lines, so only the crop is kept.
            current["cotton"] = True
    return products


def parse_banned(path: Path) -> list[dict]:
    lines = _pdf_lines(path)
    text = "\n".join(lines)
    sections = [
        ("banned", "A.", "B."),
        ("banned_except_export", "B.", "C."),
        ("withdrawn", "C.", "II. PESTICIDES REFUSED"),
        ("refused", "II. PESTICIDES REFUSED", "III. PESTICIDES RESTRICTED"),
    ]
    found = []
    for status, start, end in sections:
        body = text[text.index(start) + len(start): text.index(end, text.index(start) + 1)]
        for match in re.finditer(r"^\s*\d+\.\s*(.+)$", body, re.MULTILINE):
            name = re.sub(r"\s*\(.*$", "", match.group(1)).strip(" *")
            name = TYPOS.get(name, name)
            if name and not name.lower().startswith("name of"):
                found.append({"name": name, "status": status})
    return found


def main():
    parser = argparse.ArgumentParser(description="Build knowledge/pesticides.json from the CIB&RC PDFs.")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--updated", default="30.09.2026", help="date printed on the MUP lists")
    args = parser.parse_args()

    products = []
    for category, filename in SOURCES.items():
        found = parse_mup(args.folder / filename, category)
        print(f"  {filename}: {len(found)} products, {sum(p['cotton'] for p in found)} registered for cotton")
        products += found

    banned = parse_banned(args.folder / BANNED_FILE)
    print(f"  {BANNED_FILE}: {len(banned)} banned / withdrawn / refused")

    OUT.write_text(json.dumps({
        "source": {"title": "CIB&RC Major Uses of Pesticides; banned, refused and restricted list", "url": LIST_PAGE, "updated": args.updated},
        "products": products,
        "banned": banned,
        "restricted": [{"name": n, "cotton": c, "note": note} for n, c, note in RESTRICTED],
    }, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"Wrote {len(products)} products to {OUT}")


if __name__ == "__main__":
    main()
