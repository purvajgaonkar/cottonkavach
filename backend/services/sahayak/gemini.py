"""
Minimal client for Google's Gemini API (generateContent with function
calling), over plain HTTPS so no extra SDK is needed.

Settings (backend/.env):
  GEMINI_API_KEY          key from https://aistudio.google.com/apikey (empty = AI answers off)
  GEMINI_MODEL            default gemini-2.5-flash
  GEMINI_THINKING_BUDGET  default 0 (off: faster, cheaper); empty = model default
"""
import os

import httpx

API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
TIMEOUT_SECONDS = 45


class GeminiError(Exception):
    pass


def api_key() -> str:
    return os.getenv("GEMINI_API_KEY", "").strip()


def model_name() -> str:
    return os.getenv("GEMINI_MODEL", "").strip() or "gemini-2.5-flash"


def enabled() -> bool:
    return bool(api_key())


def generate(
    system: str,
    contents: list[dict],
    tools: list[dict] | None = None,
    allow_calls: bool = True,
    json_output: bool = False,
) -> dict:
    """
    One generateContent call; returns the first candidate's content {role, parts}.
    allow_calls=False keeps the tools declared but makes the model answer in text.
    json_output=True asks for a JSON answer (no tools).
    """

    config = {"temperature": 0.2, "maxOutputTokens": 1024}
    if json_output:
        config["responseMimeType"] = "application/json"
    budget = os.getenv("GEMINI_THINKING_BUDGET", "0").strip()
    if budget:
        config["thinkingConfig"] = {"thinkingBudget": int(budget)}

    body = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": contents,
        "generationConfig": config,
    }
    if tools:
        body["tools"] = [{"functionDeclarations": tools}]
        if not allow_calls:
            body["toolConfig"] = {"functionCallingConfig": {"mode": "NONE"}}

    try:
        with httpx.Client(timeout=TIMEOUT_SECONDS) as client:
            response = client.post(
                API_URL.format(model=model_name()),
                headers={"x-goog-api-key": api_key()},
                json=body,
            )
    except httpx.RequestError as exc:
        raise GeminiError(f"Gemini unreachable: {exc}") from exc

    if response.status_code != 200:
        try:
            message = response.json()["error"]["message"]
        except (ValueError, KeyError, TypeError):
            message = response.text[:200]
        raise GeminiError(f"Gemini HTTP {response.status_code}: {message}")

    candidates = response.json().get("candidates") or []
    if not candidates or "content" not in candidates[0]:
        reason = candidates[0].get("finishReason") if candidates else "no candidates"
        raise GeminiError(f"Gemini returned no answer ({reason})")
    content = candidates[0]["content"]
    content.setdefault("parts", [])
    return content
