"""
Tests for Kapas Sahayak (the cotton assistant).

Run from backend/:  python -m unittest discover tests -v

Uses a throw-away SQLite database, the demo disease model and no market
sync. Gemini is replaced by a scripted fake, so no API key or network is
needed.
"""
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

_TMP = tempfile.mkdtemp()
os.environ.update({
    "DATABASE_URL": f"sqlite:///{Path(_TMP, 'test.db').as_posix()}",
    "USE_MOCK_MODEL": "true",
    "MARKET_AUTO_SYNC": "false",
    "GEMINI_API_KEY": "",
    "PIN_LOGIN_ENABLED": "true",
})

from fastapi.testclient import TestClient  # noqa: E402

from main import app  # noqa: E402
from services.sahayak import agent, gemini, knowledge  # noqa: E402

client = TestClient(app)


def _new_farmer(mobile: str, state: str = "Maharashtra") -> str:
    user_id = client.post("/api/auth/pin/register", json={"mobile": mobile, "pin": "4321"}).json()["user_id"]
    client.post(f"/api/farmer/{user_id}/profile", json={
        "name": "Test Farmer", "state": state, "district": "Yavatmal", "village": "Wadhona",
        "farm_size_acres": 5, "sowing_date": "2026-06-20",
    })
    return user_id


class KnowledgeTests(unittest.TestCase):
    def test_marathi_question_finds_marathi_pest_guidance(self):
        results = knowledge.search("गुलाबी बोंडअळी साठी किती कामगंध सापळे लावावे", k=3, lang="mr")
        self.assertEqual(results[0]["id"], "pest_pink_bollworm:mr")

    def test_hindi_question_finds_claim_steps(self):
        ids = [p["id"] for p in knowledge.search("फसल नुकसान बीमा दावा 72 घंटे", k=3, lang="hi")]
        self.assertIn("pmfby_claim:hi", ids)

    def test_english_question_reaches_official_ipm_package(self):
        results = knowledge.search("pheromone trap monitoring pink bollworm", k=4, lang="en")
        self.assertTrue(any(p["kind"] == "document" for p in results))

    def test_index_has_no_pesticide_dose_tables(self):
        texts = " ".join(p["text"] for p in knowledge.index().passages if p["kind"] == "document")
        self.assertNotRegex(texts, r"(?i)\bdosage\b")


class SearchModeTests(unittest.TestCase):
    """Without GEMINI_API_KEY the assistant answers with guidance passages."""

    def test_status_reports_ai_off(self):
        body = client.get("/api/sahayak/status").json()
        self.assertFalse(body["ai_enabled"])
        self.assertGreater(body["passages"], 200)

    def test_ask_returns_passages_and_saves_history(self):
        user_id = _new_farmer("9000000001")
        response = client.post(f"/api/sahayak/{user_id}/ask", json={"question": "फवारणी करताना काय काळजी घ्यावी", "lang": "mr"})
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["mode"], "search")
        self.assertEqual(body["notice"], "no_api_key")
        self.assertTrue(body["sources"])
        self.assertTrue(all(s["id"].startswith("S") for s in body["sources"]))

        history = client.get(f"/api/sahayak/{user_id}/messages").json()
        self.assertEqual([m["role"] for m in history], ["user", "assistant"])

        client.delete(f"/api/sahayak/{user_id}/messages")
        self.assertEqual(client.get(f"/api/sahayak/{user_id}/messages").json(), [])

    def test_validation_and_unknown_farmer(self):
        user_id = _new_farmer("9000000002")
        self.assertEqual(client.post(f"/api/sahayak/{user_id}/ask", json={"question": "x", "lang": "mr"}).status_code, 422)
        self.assertEqual(client.post(f"/api/sahayak/{user_id}/ask", json={"question": "hello", "lang": "fr"}).status_code, 422)
        self.assertEqual(client.post("/api/sahayak/nobody/ask", json={"question": "hello", "lang": "en"}).status_code, 404)


def _scripted_gemini(replies):
    """A fake gemini.generate that returns the given contents in order and records each call."""
    calls = []

    def generate(system, contents, tools=None, allow_calls=True):
        calls.append({"system": system, "contents": list(contents), "tools": tools, "allow_calls": allow_calls})
        return replies[len(calls) - 1]

    return generate, calls


class AgentTests(unittest.TestCase):
    """The tool-calling loop, with Gemini replaced by a script."""

    def test_tools_run_and_answer_cites_their_results(self):
        user_id = _new_farmer("9000000003")
        generate, calls = _scripted_gemini([
            {"role": "model", "parts": [
                {"functionCall": {"name": "get_my_farm", "args": {}}},
                {"functionCall": {"name": "search_cotton_guidance", "args": {"query": "pink bollworm pheromone trap"}}},
            ]},
            {"role": "model", "parts": [{"text": "तुमचे पीक बोंडे भरण्याच्या टप्प्यात आहे [F1]. हेक्टरी 5 सापळे लावा [S1, S99].\nCONFIDENCE: high"}]},
        ])
        with mock.patch.object(gemini, "enabled", return_value=True), mock.patch.object(gemini, "generate", generate):
            body = client.post(f"/api/sahayak/{user_id}/ask", json={"question": "बोंडअळीसाठी काय करू?", "lang": "mr"}).json()

        self.assertEqual(body["mode"], "full")
        self.assertEqual(body["tools_used"], ["get_my_farm", "search_cotton_guidance"])
        self.assertEqual([s["id"] for s in body["sources"]], ["F1", "S1"])
        self.assertNotIn("S99", body["text"])  # invented citation removed
        self.assertNotIn("CONFIDENCE", body["text"])
        self.assertFalse(body["needs_expert"])
        self.assertIn("Marathi", calls[0]["system"])

        # The tool results went back to the model, with the farm's stage in them.
        responses = calls[1]["contents"][-1]["parts"]
        farm = responses[0]["functionResponse"]["response"]
        self.assertEqual(farm["district"], "Yavatmal")
        self.assertIn("stage", farm["crop_stage"])

    def test_low_confidence_or_uncited_answer_goes_to_expert(self):
        user_id = _new_farmer("9000000004")
        generate, _ = _scripted_gemini([{"role": "model", "parts": [{"text": "I am not sure.\nCONFIDENCE: low"}]}])
        with mock.patch.object(gemini, "enabled", return_value=True), mock.patch.object(gemini, "generate", generate):
            body = client.post(f"/api/sahayak/{user_id}/ask", json={"question": "Will it rain gold?", "lang": "en"}).json()
        self.assertTrue(body["needs_expert"])

    def test_pest_tool_respects_region_rule(self):
        user_id = _new_farmer("9000000005", state="Gujarat")
        generate, calls = _scripted_gemini([
            {"role": "model", "parts": [{"functionCall": {"name": "get_pest_risk", "args": {}}}]},
            {"role": "model", "parts": [{"text": "Pest warnings are only for Maharashtra.\nCONFIDENCE: low"}]},
        ])
        with mock.patch.object(gemini, "enabled", return_value=True), mock.patch.object(gemini, "generate", generate):
            client.post(f"/api/sahayak/{user_id}/ask", json={"question": "pest risk?", "lang": "en"})
        result = calls[1]["contents"][-1]["parts"][0]["functionResponse"]["response"]
        self.assertFalse(result["available"])

    def test_gemini_failure_falls_back_to_search(self):
        user_id = _new_farmer("9000000006")

        def failing(*args, **kwargs):
            raise gemini.GeminiError("HTTP 429: quota")

        with mock.patch.object(gemini, "enabled", return_value=True), mock.patch.object(gemini, "generate", failing):
            body = client.post(f"/api/sahayak/{user_id}/ask", json={"question": "spray safety", "lang": "en"}).json()
        self.assertEqual(body["mode"], "search")
        self.assertEqual(body["notice"], "ai_unavailable")

    def test_last_round_forbids_more_tool_calls(self):
        user_id = _new_farmer("9000000007")
        loop = {"role": "model", "parts": [{"functionCall": {"name": "search_cotton_guidance", "args": {"query": "boll"}}}]}
        final = {"role": "model", "parts": [{"text": "Done [S1].\nCONFIDENCE: high"}]}
        generate, calls = _scripted_gemini([loop] * agent.MAX_TOOL_ROUNDS + [final])
        with mock.patch.object(gemini, "enabled", return_value=True), mock.patch.object(gemini, "generate", generate):
            body = client.post(f"/api/sahayak/{user_id}/ask", json={"question": "bolls", "lang": "en"}).json()
        self.assertEqual(body["text"], "Done [S1].")
        self.assertFalse(calls[-1]["allow_calls"])
        self.assertTrue(all(c["allow_calls"] for c in calls[:-1]))


if __name__ == "__main__":
    unittest.main()
