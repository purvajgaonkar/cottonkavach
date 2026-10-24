"""
Search over Kapas Sahayak's knowledge index (knowledge/passages.json).

BM25 keyword ranking: small, fast, needs no model or GPU, and its matches
can be explained ("these words matched"). Words are split on anything that
is not a Latin letter, digit or Devanagari letter/sign, so Marathi and
Hindi questions match Marathi and Hindi passages directly; the agent also
searches in English to reach the English-only documents.
"""
import json
import math
import re
from collections import Counter
from functools import lru_cache

from services.sahayak.build import OUT as PASSAGES_FILE

K1 = 1.5
B = 0.75

# Devanagari block without the danda (।) and double danda (॥) punctuation.
_TOKEN = re.compile(r"[0-9a-zऀ-ॣ०-ॿ]+")

STOPWORDS = {
    # English
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does", "for", "from", "how", "i", "in",
    "is", "it", "my", "of", "on", "or", "should", "the", "this", "to", "what", "when", "which", "with", "you", "your",
    # Marathi
    "आहे", "आहेत", "आणि", "का", "काय", "कसे", "कशी", "कधी", "की", "तर", "ते", "हे", "ही", "मी", "माझ्या", "मला",
    "व", "या", "वर", "ला", "ने", "चा", "ची", "चे", "करावे", "करू",
    # Hindi
    "है", "हैं", "और", "का", "की", "के", "को", "में", "से", "पर", "क्या", "कैसे", "कब", "मैं", "मेरे", "मुझे",
    "यह", "वह", "भी", "तो", "करें", "करना", "चाहिए",
}


def tokenize(text: str) -> list[str]:
    tokens = []
    for token in _TOKEN.findall(text.lower()):
        if token in STOPWORDS or len(token) < 2:
            continue
        # Light English plural folding: "traps" -> "trap", "bolls" -> "boll".
        if token.isascii() and len(token) > 3 and token.endswith("s") and not token.endswith("ss"):
            token = token[:-1]
        tokens.append(token)
    return tokens


class Index:
    def __init__(self, passages: list[dict]):
        self.passages = passages
        self.docs = [Counter(tokenize(f"{p['title']} {p['text']}")) for p in passages]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.avg_length = sum(self.lengths) / max(len(self.lengths), 1)
        df = Counter(term for doc in self.docs for term in doc)
        n = len(passages)
        self.idf = {term: math.log(1 + (n - f + 0.5) / (f + 0.5)) for term, f in df.items()}

    def search(self, query: str, k: int = 4, langs: tuple[str, ...] | None = None, kinds: set[str] | None = None) -> list[dict]:
        terms = tokenize(query)
        if not terms:
            return []
        scored = []
        for i, doc in enumerate(self.docs):
            passage = self.passages[i]
            if langs and passage["lang"] not in langs:
                continue
            if kinds and passage["kind"] not in kinds:
                continue
            score = 0.0
            norm = K1 * (1 - B + B * self.lengths[i] / self.avg_length)
            for term in terms:
                f = doc.get(term)
                if f:
                    score += self.idf[term] * f * (K1 + 1) / (f + norm)
            if score > 0:
                scored.append((score, i))
        scored.sort(reverse=True)
        return [{**self.passages[i], "score": round(score, 2)} for score, i in scored[:k]]


@lru_cache(maxsize=1)
def index() -> Index:
    data = json.loads(PASSAGES_FILE.read_text(encoding="utf-8"))
    return Index(data["passages"])


def search(query: str, k: int = 4, lang: str | None = None) -> list[dict]:
    """Best passages for the query, from the farmer's language and English documents."""

    langs = (lang, "en") if lang and lang != "en" else None
    return index().search(query, k=k, langs=langs)


def stats() -> dict:
    passages = index().passages
    documents = {p["source"]["title"] for p in passages}
    return {"passages": len(passages), "documents": len(documents)}
