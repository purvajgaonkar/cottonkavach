"""
Build Kapas Sahayak's knowledge index, backend/knowledge/passages.json.

Two inputs:
  - knowledge/app_guidance.json: the app's own guidance in English, Marathi
    and Hindi (exported by frontend/scripts/export-guidance.mjs);
  - knowledge/sources/*.pdf|*.txt|*.md: official documents, described in
    knowledge/sources/sources.json (title, publisher, year, url, language).

To add a document (e.g. a PDKV Akola or VNMKV Parbhani cotton advisory),
drop it in knowledge/sources/, add an entry to sources.json and run, from
backend/:

    python -m services.sahayak.build

Reading PDFs needs `pypdf` (pip install pypdf). The server itself only
reads the finished passages.json.
"""
import json
import re
from pathlib import Path

KNOWLEDGE_DIR = Path(__file__).resolve().parents[2] / "knowledge"
SOURCES_DIR = KNOWLEDGE_DIR / "sources"
OUT = KNOWLEDGE_DIR / "passages.json"

CHUNK_WORDS = 140
OVERLAP_WORDS = 30
MIN_WORDS = 25

# Pesticide product and dose tables are left out of the index: the app never
# names a pesticide or dose (treatment advice is the KVK's job, module 4).
PESTICIDE_DOSE = re.compile(
    r"\b\d+(\.\d+)?\s?%\s?(EC|WP|SC|SL|WG|WDG|DP|CS|OD|FS|ZC|SP|GR)\b|\bdosage\b|\ba\.\s?i\.",
    re.IGNORECASE,
)


def _clean(text: str) -> str:
    text = text.replace("­", "").replace("�", " ")
    text = re.sub(r"-\n(\w)", r"\1", text)  # words hyphenated across lines
    return re.sub(r"\s+", " ", text).strip()


def _is_contents_page(text: str) -> bool:
    return text.count("....") > 5


def _chunks(words: list[str]):
    step = CHUNK_WORDS - OVERLAP_WORDS
    for start in range(0, max(len(words) - OVERLAP_WORDS, 1), step):
        piece = words[start:start + CHUNK_WORDS]
        if len(piece) >= MIN_WORDS:
            yield " ".join(piece)


def _document_pages(path: Path) -> list[str]:
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader

        return [page.extract_text() or "" for page in PdfReader(path).pages]
    return [path.read_text(encoding="utf-8")]


def document_passages() -> list[dict]:
    manifest = json.loads((SOURCES_DIR / "sources.json").read_text(encoding="utf-8"))
    passages = []
    skipped = 0
    for filename, meta in manifest.items():
        path = SOURCES_DIR / filename
        if not path.exists():
            print(f"  skipped {filename}: file not found")
            continue
        stem = path.stem
        source = {k: meta.get(k) for k in ("title", "publisher", "year", "url")}
        pages = _document_pages(path)
        for number, raw in enumerate(pages, start=1):
            if number <= meta.get("skip_pages", 0):
                continue
            text = _clean(raw)
            if _is_contents_page(text):
                continue
            for i, chunk in enumerate(_chunks(text.split())):
                if PESTICIDE_DOSE.search(chunk):
                    skipped += 1
                    continue
                passages.append({
                    "id": f"{stem}:p{number}:{i}",
                    "kind": "document",
                    "lang": meta.get("lang", "en"),
                    "title": meta["title"],
                    "text": chunk,
                    "source": {**source, "page": number if path.suffix.lower() == ".pdf" else None},
                })
        print(f"  {filename}: {len(pages)} pages")
    print(f"  left out {skipped} passages with pesticide products or doses")
    return passages


def app_passages() -> list[dict]:
    data = json.loads((KNOWLEDGE_DIR / "app_guidance.json").read_text(encoding="utf-8"))
    passages = []
    for item in data["passages"]:
        for lang, text in item["text"].items():
            if text.strip():
                passages.append({
                    "id": f"{item['id']}:{lang}",
                    "kind": item["kind"],
                    "lang": lang,
                    "title": item["title"][lang],
                    "text": text,
                    "source": item["source"],
                })
    return passages


def main():
    passages = app_passages() + document_passages()
    OUT.write_text(json.dumps({"passages": passages}, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"Wrote {len(passages)} passages to {OUT}")


if __name__ == "__main__":
    main()
