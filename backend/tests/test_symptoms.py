"""
Tests for the symptom check (describe the problem, answer questions, see likely causes).

Run from backend/:  python -m unittest discover tests -v
"""
import json
import unittest
from unittest import mock

import tests  # noqa: F401 -- test database and settings, before the app is imported
from fastapi.testclient import TestClient

from database.db import SessionLocal
from main import app
from models.models import SymptomCheck
from services import symptom_check, symptom_extract
from services.sahayak import gemini

client = TestClient(app)

# A farmer who has a condition answers "yes" to these symptoms and "no" to the rest.
CASES = {
    "bacterial_blight": ({"spots_angular", "spots_water_soaked", "spots_along_veins"}, "spots"),
    "curl_virus": ({"leaf_curl_up", "vein_thickening", "leaf_outgrowth", "plant_stunted", "whitefly_seen"}, "curling"),
    "grey_mildew": ({"white_powder_underside", "lower_leaves_first", "spots_angular", "leaves_shedding"}, "powder"),
    "alternaria_leaf_spot": ({"spots_concentric_rings", "leaves_shedding"}, "spots"),
    "fusarium_wilt": ({"plant_wilting", "lower_leaves_first", "yellow_between_veins", "leaves_shedding", "desi_cotton"}, "wilting"),
    "verticillium_wilt": ({"tiger_stripes", "yellow_between_veins", "lower_leaves_first", "plant_wilting", "cool_weather"}, "wilting"),
    "root_rot": ({"plant_wilting", "sudden_wilt_leaves_attached", "pulls_out_easily", "field_patches"}, "wilting"),
    "jassid_damage": ({"jassid_seen", "leaf_curl_down", "edges_yellow_red_brown"}, "curling"),
    "thrips_damage": ({"silvery_patches", "leaf_curl_up", "plant_stunted"}, "curling"),
    "whitefly_sooty_mould": ({"whitefly_seen", "sticky_black_coating"}, "insects"),
    "leaf_reddening": ({"leaf_reddening_whole", "lower_leaves_first"}, "red"),
}


def _session(truth: set[str], group: str | None, answers: dict | None = None) -> tuple[dict, int]:
    answers, asked = dict(answers or {}), 0
    while True:
        result = symptom_check.assess(answers, "en", asked, group)
        if result["done"]:
            return result, asked
        feature = result["question"]["feature"]
        answers[feature] = "yes" if feature in truth else "no"
        asked += 1


def _farmer(mobile: str) -> str:
    return client.post("/api/auth/pin/register", json={"mobile": mobile, "pin": "4321"}).json()["user_id"]


class SymptomTableTests(unittest.TestCase):
    def test_every_condition_has_sources_names_and_next_steps(self):
        data = symptom_check.table()
        for cid, condition in data["conditions"].items():
            self.assertTrue(condition["pages"], cid)
            self.assertEqual(set(condition["name"]), {"en", "mr", "hi"}, cid)
            self.assertEqual(set(data["next"][cid]), {"en", "mr", "hi"}, cid)
            for fid in condition["features"]:
                self.assertIn(fid, data["features"], f"{cid}: {fid}")
        for fid, feature in data["features"].items():
            for lang in ("en", "mr", "hi"):
                self.assertTrue(feature[lang], f"{fid} {lang}")
        for group in data["groups"].values():
            for cid in group["conditions"]:
                self.assertIn(cid, data["conditions"])

    def test_no_chemicals_in_next_steps(self):
        text = json.dumps(symptom_check.table()["next"]).lower()
        for word in ("imidacloprid", "copper", "streptocycline", "carbendazim", "mancozeb", "dose", "ml per", "gram per"):
            self.assertNotIn(word, text)


class SymptomEngineTests(unittest.TestCase):
    def test_every_condition_is_found_from_the_starting_choice(self):
        for condition, (truth, group) in CASES.items():
            result, asked = _session(truth, group)
            self.assertEqual(result["ranking"][0]["condition"], condition, condition)
            self.assertLessEqual(asked, symptom_check.MAX_QUESTIONS)

    def test_curling_from_insects_is_told_apart_from_the_virus(self):
        # Curling leaves + jassids: jassid damage, not leaf curl virus.
        result, _ = _session(CASES["jassid_damage"][0], None, {"leaf_curl_down": "yes", "jassid_seen": "yes"})
        self.assertEqual(result["ranking"][0]["condition"], "jassid_damage")

    def test_strong_needs_a_telltale_symptom(self):
        # Curling + stunted + whitefly, but no thick veins or outgrowths: not yet "strong" leaf curl.
        result = symptom_check.assess({"leaf_curl_up": "yes", "plant_stunted": "yes", "whitefly_seen": "yes"}, "en")
        self.assertNotEqual(result["ranking"][0]["level"], "strong")
        self.assertIsNotNone(result["question"])

    def test_nothing_known_shows_no_match(self):
        result = symptom_check.assess({}, "mr")
        self.assertEqual(result["ranking"], [])
        self.assertTrue(result["no_clear_match"])
        self.assertTrue(result["question"]["text"])

    def test_results_carry_reasons_and_sources_in_the_language(self):
        result = symptom_check.assess({"white_powder_underside": "yes", "lower_leaves_first": "yes", "spots_angular": "yes"}, "mr")
        top = result["ranking"][0]
        self.assertEqual(top["condition"], "grey_mildew")
        self.assertIn("भुकटी", " ".join(top["reasons"]))
        self.assertIn("niphm.gov.in", top["sources"][0]["url"])
        self.assertTrue(top["next_steps"])

    def test_question_limit(self):
        result = symptom_check.assess({}, "en", questions_asked=symptom_check.MAX_QUESTIONS)
        self.assertTrue(result["done"])


class ExtractionTests(unittest.TestCase):
    def test_marathi_hindi_english_keywords(self):
        mr = symptom_extract.by_keywords("पाने वरच्या बाजूला गुंडाळली आहेत आणि पानाखाली पांढऱ्या माश्या आहेत, झाडे खुजी झाली")
        self.assertEqual(mr, {"leaf_curl_up": "yes", "whitefly_seen": "yes", "plant_stunted": "yes"})
        hi = symptom_extract.by_keywords("पत्तियों के नीचे सफ़ेद पाउडर है, नीचे की पत्तियाँ पहले खराब हुईं")
        self.assertEqual(hi["white_powder_underside"], "yes")
        en = symptom_extract.by_keywords("angular water-soaked spots, branches look black, no white powder")
        self.assertEqual(en, {"spots_angular": "yes", "spots_water_soaked": "yes", "black_stem_lesion": "yes", "white_powder_underside": "no"})

    def test_negation_is_a_whole_word(self):
        # "पानाखाली" (under the leaf) contains the letters of "ना" but is not a "no".
        self.assertEqual(symptom_extract.by_keywords("पानाखाली पांढरी माशी आहे")["whitefly_seen"], "yes")
        self.assertEqual(symptom_extract.by_keywords("पांढरी माशी नाही")["whitefly_seen"], "no")

    def test_gemini_extraction_keeps_only_known_symptoms(self):
        reply = {"role": "model", "parts": [{"text": json.dumps({"symptoms": {"leaf_outgrowth": "yes", "made_up": "yes", "jassid_seen": "maybe"}})}]}
        with mock.patch.object(gemini, "enabled", return_value=True), mock.patch.object(gemini, "generate", return_value=reply):
            found, method = symptom_extract.extract("पानाखाली लहान पानासारखी वाढ")
        self.assertEqual((found, method), ({"leaf_outgrowth": "yes"}, "ai"))

    def test_gemini_failure_falls_back_to_keywords(self):
        with mock.patch.object(gemini, "enabled", return_value=True), \
                mock.patch.object(gemini, "generate", side_effect=gemini.GeminiError("quota")):
            found, method = symptom_extract.extract("पांढरी भुकटी पानाखाली")
        self.assertEqual(method, "keywords")
        self.assertEqual(found["white_powder_underside"], "yes")


class SymptomApiTests(unittest.TestCase):
    def test_full_check_is_saved(self):
        user_id = _farmer("9800000001")
        self.assertEqual(len(client.get("/api/symptoms/groups", params={"lang": "hi"}).json()), 6)

        first = client.post(f"/api/symptoms/{user_id}/check", json={
            "lang": "mr", "extract": True,
            "description": "पाने वरच्या बाजूला गुंडाळली आहेत आणि पानाखाली पांढऱ्या माश्या आहेत",
        }).json()
        self.assertEqual(first["extracted_by"], "keywords")  # no Gemini key in tests
        self.assertEqual(first["found"]["leaf_curl_up"], "yes")
        question = first["question"]["feature"]

        second = client.post(f"/api/symptoms/{user_id}/check", json={
            "lang": "mr", "check_id": first["check_id"], "questions_asked": 1,
            "answers": {**first["answers"], question: "yes"},
        }).json()
        self.assertEqual(second["check_id"], first["check_id"])
        self.assertEqual(second["answers"][question], "yes")

        db = SessionLocal()
        row = db.query(SymptomCheck).filter(SymptomCheck.id == first["check_id"]).one()
        self.assertIn("गुंडाळली", row.description)
        self.assertEqual(json.loads(row.answers_json)[question], "yes")
        db.close()

    def test_rejects_unknown_answers_and_foreign_checks(self):
        user_id = _farmer("9800000002")
        bad = client.post(f"/api/symptoms/{user_id}/check", json={"answers": {"leaf_curl_up": "maybe"}})
        self.assertEqual(bad.status_code, 422)
        other = _farmer("9800000003")
        check_id = client.post(f"/api/symptoms/{other}/check", json={"group": "spots"}).json()["check_id"]
        self.assertEqual(client.post(f"/api/symptoms/{user_id}/check", json={"check_id": check_id}).status_code, 404)


if __name__ == "__main__":
    unittest.main()
