"""
Tests for combining the photo result with the symptom description (step 2).

Run from backend/:  python -m unittest discover tests -v
"""
import json
import os
import unittest
from unittest import mock

import tests  # noqa: F401 -- test database and settings, before the app is imported
from fastapi.testclient import TestClient

from database.db import SessionLocal
from main import app
from models.models import Scan
from services import second_opinion

client = TestClient(app)


def _symptoms(condition: str | None, level: str = "strong") -> dict:
    ranking = [{"condition": condition, "level": level, "name": condition}] if condition else []
    return {"ranking": ranking, "done": True}


def _photo(label: str, confidence: float = 0.9, second: str = "healthy") -> dict:
    return {"prediction": label, "confidence": confidence,
            "top": [{"label": label, "probability": confidence}, {"label": second, "probability": 0.05}]}


class CombineTests(unittest.TestCase):
    def test_agreement_raises_confidence_and_skips_expert(self):
        result = second_opinion.combine(_photo("curl_virus", 0.95), _symptoms("curl_virus"))
        self.assertEqual((result["verdict"], result["condition"], result["confidence"]), ("agree", "curl_virus", "high"))
        self.assertFalse(result["needs_expert"])

    def test_agreement_with_unsure_photo_still_goes_to_expert(self):
        result = second_opinion.combine(_photo("curl_virus", 0.55), _symptoms("curl_virus"))
        self.assertEqual((result["verdict"], result["confidence"]), ("agree", "medium"))
        self.assertTrue(result["needs_expert"])

    def test_description_matching_second_choice_is_partial(self):
        result = second_opinion.combine(_photo("curl_virus", second="bacterial_blight"), _symptoms("bacterial_blight"))
        self.assertEqual(result["verdict"], "partial")
        self.assertIsNone(result["condition"])  # no guess between them
        self.assertTrue(result["needs_expert"])

    def test_disagreement_goes_to_expert(self):
        result = second_opinion.combine(_photo("curl_virus"), _symptoms("fusarium_wilt"))
        self.assertEqual((result["verdict"], result["confidence"]), ("disagree", "low"))
        self.assertTrue(result["needs_expert"])
        healthy = second_opinion.combine(_photo("healthy"), _symptoms("bacterial_blight"))
        self.assertEqual(healthy["verdict"], "disagree")

    def test_conditions_the_photo_model_cannot_see(self):
        # The pattern from testing: grey (powdery) mildew photos come out as curl virus.
        result = second_opinion.combine(_photo("curl_virus", 0.99), _symptoms("grey_mildew"))
        self.assertEqual(result["verdict"], "photo_blind")
        self.assertTrue(result["needs_expert"])
        pest = second_opinion.combine(_photo("curl_virus"), _symptoms("jassid_damage"))
        self.assertEqual(pest["verdict"], "photo_blind")

    def test_one_side_missing(self):
        self.assertEqual(second_opinion.combine(_photo("retake", 0.3), _symptoms("curl_virus"))["verdict"], "symptoms_only")
        self.assertEqual(second_opinion.combine(_photo("curl_virus"), _symptoms(None))["verdict"], "photo_only")
        self.assertEqual(second_opinion.combine(_photo("curl_virus"), _symptoms("curl_virus", "unlikely"))["verdict"], "photo_only")


class CombinedApiTests(unittest.TestCase):
    def setUp(self):
        mobile = str(9810000000 + int.from_bytes(os.urandom(2), "big"))
        self.user = client.post("/api/auth/pin/register", json={"mobile": mobile, "pin": "4321"}).json()["user_id"]
        client.post(f"/api/farmer/{self.user}/profile", json={"state": "Maharashtra", "district": "Akola"})
        db = SessionLocal()
        scan = Scan(user_id=self.user, prediction="curl_virus", confidence=0.99, model_version="CottonNet (test)",
                    is_demo=False, top_json=json.dumps([{"label": "curl_virus", "probability": 0.99}]))
        db.add(scan)
        db.commit()
        self.scan_id = scan.id
        db.close()

    def _finish(self, answers: dict, **extra) -> dict:
        body = {"lang": "en", "scan_id": self.scan_id, "answers": answers, "questions_asked": 8, **extra}
        return client.post(f"/api/symptoms/{self.user}/check", json=body).json()

    def test_finished_check_from_a_scan_is_combined(self):
        result = self._finish({"white_powder_underside": "yes", "lower_leaves_first": "yes", "spots_angular": "yes"})
        self.assertTrue(result["done"])
        self.assertEqual(result["combined"]["verdict"], "photo_blind")
        self.assertEqual(result["combined"]["symptoms"]["condition"], "grey_mildew")

    def test_expert_sees_the_description(self):
        check = self._finish({"leaf_curl_up": "yes", "leaf_outgrowth": "yes", "vein_thickening": "yes"},
                             description="leaves curling up with outgrowths underneath")
        self.assertEqual(check["combined"]["verdict"], "agree")
        sent = client.post(
            f"/api/expert/farmer/{self.user}/queries",
            data={"scan_id": self.scan_id, "symptom_check_id": check["check_id"]},
            files={"image": ("leaf.jpg", b"\xff\xd8\xff fake jpeg", "image/jpeg")},
        )
        self.assertEqual(sent.status_code, 201)
        with mock.patch.dict(os.environ, {"EXPERT_ACCESS_CODE": "exp"}):
            queue = client.get("/api/expert/review/queries", headers={"X-Expert-Code": "exp"}).json()
        item = next(q for q in queue if q["scan_id"] == self.scan_id)
        self.assertEqual(item["symptoms"]["verdict"], "agree")
        self.assertIn("outgrowths", item["symptoms"]["description"])

    def test_check_finished_after_sending_is_attached(self):
        client.post(f"/api/expert/farmer/{self.user}/queries", data={"scan_id": self.scan_id},
                    files={"image": ("leaf.jpg", b"\xff\xd8\xff fake jpeg", "image/jpeg")})
        self._finish({"jassid_seen": "yes", "edges_yellow_red_brown": "yes"})
        with mock.patch.dict(os.environ, {"EXPERT_ACCESS_CODE": "exp"}):
            queue = client.get("/api/expert/review/queries", headers={"X-Expert-Code": "exp"}).json()
        item = next(q for q in queue if q["scan_id"] == self.scan_id)
        self.assertEqual(item["symptoms"]["verdict"], "photo_blind")


if __name__ == "__main__":
    unittest.main()


class ExpertExportTests(unittest.TestCase):
    def test_export_includes_the_description_and_verdict(self):
        setup = CombinedApiTests()
        setup.setUp()
        check = setup._finish({"leaf_curl_up": "yes", "leaf_outgrowth": "yes", "vein_thickening": "yes"}, description="पाने वर गुंडाळली")
        client.post(f"/api/expert/farmer/{setup.user}/queries", data={"scan_id": setup.scan_id, "symptom_check_id": check["check_id"]},
                    files={"image": ("leaf.jpg", b"\xff\xd8\xff fake jpeg", "image/jpeg")})
        with mock.patch.dict(os.environ, {"EXPERT_ACCESS_CODE": "exp"}):
            queue = client.get("/api/expert/review/queries", headers={"X-Expert-Code": "exp"}).json()
            qid = next(q["id"] for q in queue if q["scan_id"] == setup.scan_id)
            client.post(f"/api/expert/review/queries/{qid}/answer", headers={"X-Expert-Code": "exp"},
                        json={"label": "curl_virus", "reply": "Leaf curl. Control whitefly.", "expert_name": "KVK Akola"})
            csv_text = client.get("/api/expert/review/export.csv", params={"code": "exp"}).text
        self.assertIn("farmer_description", csv_text.splitlines()[0])
        row = next(line for line in csv_text.splitlines() if "पाने वर गुंडाळली" in line)
        self.assertIn("agree", row)
