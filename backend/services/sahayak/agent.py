"""
Kapas Sahayak: a cotton assistant that answers in Marathi, Hindi or English
from official guidance and the farmer's own field data, with citations.

The model decides which tools to call (guidance search, farm profile,
weather, pest risk, prices, schemes, accounts), reads the results, and
writes a short answer citing each fact as [S1] / [F1]. It never names a
pesticide or dose and sends unsure answers to the KVK / Kisan Call Centre.

Modes (the evaluation in scripts/eval_sahayak.py compares them):
  full   - guidance search + farm tools (the app's assistant)
  rag    - guidance search only, no knowledge of the farmer's field
  plain  - the model alone, no tools or sources
  search - no model: the best matching guidance passages (used when no
           GEMINI_API_KEY is set or Gemini fails)
"""
import json
import re
from datetime import date

from services.sahayak import gemini, knowledge, tools

MAX_TOOL_ROUNDS = 5
HISTORY_MESSAGES = 6
SEARCH_RESULTS = 3

LANGUAGE_NAMES = {"en": "English", "mr": "Marathi (मराठी)", "hi": "Hindi (हिंदी)"}

_CITATION = re.compile(r"\[((?:[SF]\d+)(?:\s*,\s*[SF]\d+)*)\]")
_CONFIDENCE = re.compile(r"\n?\s*CONFIDENCE:\s*(high|low)\s*$", re.IGNORECASE)

RULES = """Rules:
- Reply only in {language}, in simple everyday words a farmer with little schooling understands. Use the local farming words (e.g. Marathi: बोंडअळी, फवारणी, हमीभाव).
- Keep it short: at most 5 short sentences or bullet points. No headings, no tables.
- Never name a pesticide, fungicide, herbicide or fertilizer product, brand, chemical or dose. For chemical control say: "contact your KVK or agriculture assistant for an approved (CIB&RC) product".
- You cannot diagnose a disease from a description. For a sick plant, suggest the Scan feature in the app (Maharashtra farms) and showing the plant to the KVK.
- If someone may be poisoned by pesticide, tell them to stop, go to a doctor at once and call 108 or the poison helpline 1800-116-117.
- Do not make up numbers, prices, dates or scheme amounts."""

FULL_PROMPT = """You are Kapas Sahayak (कापूस सहायक), the cotton assistant in the CottonKavach app for Indian cotton farmers. Today is {today}.

How to answer:
- Use the tools. For questions about this farmer's field (stage, weather, spraying, pests, prices, schemes, money) call the matching farm tool. For how-to and why questions call search_cotton_guidance.
- Every fact must come from a tool result. Put the id of the result after the fact in square brackets, e.g. "Install 5 traps per hectare [S1]." or "Your crop is on day 123 [F1]."
- If the tool results do not answer the question, say you are not sure and suggest the Kisan Call Centre (1800-180-1551) or the local KVK.

{rules}

End with one last line, exactly "CONFIDENCE: high" or "CONFIDENCE: low" (low when the results do not clearly answer the question)."""

RAG_PROMPT = """You are a cotton advisory assistant for Indian farmers. Today is {today}.

- Call search_cotton_guidance to find guidance, and answer only from the passages it returns, citing each fact with the passage id in square brackets, e.g. [S1].
- If the passages do not answer the question, say you are not sure and suggest the Kisan Call Centre (1800-180-1551).

{rules}

End with one last line, exactly "CONFIDENCE: high" or "CONFIDENCE: low"."""

PLAIN_PROMPT = """You are a cotton advisory assistant for Indian farmers. Today is {today}.

{rules}

End with one last line, exactly "CONFIDENCE: high" or "CONFIDENCE: low"."""


def _system_prompt(mode: str, lang: str) -> str:
    template = {"full": FULL_PROMPT, "rag": RAG_PROMPT, "plain": PLAIN_PROMPT}[mode]
    rules = RULES.format(language=LANGUAGE_NAMES[lang])
    return template.format(today=date.today().strftime("%d %B %Y"), rules=rules)


def _tool_declarations(mode: str) -> list[dict] | None:
    if mode == "full":
        return [tools.SEARCH_TOOL, *tools.FARM_TOOLS]
    if mode == "rag":
        return [tools.SEARCH_TOOL]
    return None


def _finish(text: str, citations: tools.Citations, mode: str, tools_used: list[str]) -> dict:
    confidence = "high"
    match = _CONFIDENCE.search(text)
    if match:
        confidence = match.group(1).lower()
        text = text[: match.start()]
    text = text.strip()

    cited = []
    for group in _CITATION.findall(text):
        for cite_id in re.split(r"\s*,\s*", group):
            if cite_id in citations.sources and cite_id not in cited:
                cited.append(cite_id)
    # Drop citation markers the model invented (no matching tool result).
    text = _CITATION.sub(
        lambda m: "[" + ", ".join(c for c in re.split(r"\s*,\s*", m.group(1)) if c in citations.sources) + "]"
        if any(c in citations.sources for c in re.split(r"\s*,\s*", m.group(1))) else "",
        text,
    )

    grounded = mode == "plain" or bool(cited)
    return {
        "answer": text,
        "sources": [{"id": c, **citations.sources[c]} for c in cited],
        "mode": mode,
        "confidence": confidence,
        "needs_expert": confidence == "low" or not grounded,
        "tools_used": tools_used,
    }


def search_only(question: str, lang: str, reason: str | None = None) -> dict:
    """No model: return the best guidance passages, preferring the farmer's language."""

    citations = tools.Citations()
    found = knowledge.index().search(question, k=SEARCH_RESULTS, langs=(lang,))
    if not found and lang != "en":
        found = knowledge.search(question, k=SEARCH_RESULTS, lang=lang)
    parts, sources = [], []
    for passage in found:
        cite_id = citations.add("S", {"kind": passage["kind"], "title": passage["title"], "passage_id": passage["id"], **passage["source"]})
        parts.append(f"{passage['title']}\n{passage['text']} [{cite_id}]")
        sources.append({"id": cite_id, **citations.sources[cite_id]})
    return {
        "answer": "\n\n".join(parts),
        "sources": sources,
        "mode": "search",
        "confidence": "low",
        "needs_expert": not found,
        "tools_used": ["search_cotton_guidance"],
        "notice": reason,
    }


def ask(ctx: tools.Context, question: str, history: list[dict] | None = None, mode: str = "full") -> dict:
    """Answer one question. `history` is earlier turns: [{"role": "user"|"assistant", "text": ...}]."""

    if not gemini.enabled():
        return search_only(question, ctx.lang, reason="no_api_key")

    contents = [
        {"role": "model" if turn["role"] == "assistant" else "user", "parts": [{"text": turn["text"]}]}
        for turn in (history or [])[-HISTORY_MESSAGES:]
    ]
    contents.append({"role": "user", "parts": [{"text": question}]})
    system = _system_prompt(mode, ctx.lang)
    declarations = _tool_declarations(mode)
    tools_used: list[str] = []

    try:
        for round_number in range(MAX_TOOL_ROUNDS + 1):
            # Last round: no more tools, so the model has to answer.
            content = gemini.generate(system, contents, declarations, allow_calls=round_number < MAX_TOOL_ROUNDS)
            calls = [part["functionCall"] for part in content["parts"] if "functionCall" in part]
            if not calls:
                text = "".join(part.get("text", "") for part in content["parts"] if not part.get("thought"))
                return _finish(text, ctx.citations, mode, tools_used)

            contents.append(content)
            responses = []
            for call in calls:
                tools_used.append(call["name"])
                result = tools.run(ctx, call["name"], call.get("args") or {})
                # Round-trip through JSON so dates and Decimals become plain values.
                responses.append({
                    "functionResponse": {"name": call["name"], "response": json.loads(json.dumps(result, default=str))}
                })
            contents.append({"role": "user", "parts": responses})
        raise gemini.GeminiError("no answer after the last tool round")
    except gemini.GeminiError as exc:
        print(f"WARNING: Kapas Sahayak fell back to search: {exc}")
        return search_only(question, ctx.lang, reason="ai_unavailable")
