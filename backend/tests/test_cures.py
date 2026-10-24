"""
Tests for the cure advice (step 3): sources, safety checks and the gate.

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
from models.models import ExpertQuery, Scan, SymptomCheck
from services import cures, labels, symptom_check

client = TestClient(app)
_mobiles = iter(range(9820000000, 9830000000))

PYRETHROIDS = ("cypermethrin", "deltamethrin", "lambda", "bifenthrin", "fenvalerate", "fenpropathrin", "cyfluthrin", "permethrin")
SUCKING_PESTS = ("jassid_damage", "whitefly_sooty_mould", "thrips_damage", "curl_virus")


def _farmer() -> str:
    user_id = client.post("/api/auth/pin/register", json={"mobile": str(next(_mobiles)), "pin": "4321"}).json()["user_id"]
    client.post(f"/api/farmer/{user_id}/profile", json={"state": "Maharashtra", "district": "Akola"})
    return user_id


def _check(user_id: str, **fields) -> str:
    db = SessionLocal()
    row = SymptomCheck(user_id=user_id, lang="en", **fields)
    db.add(row)
    db.commit()
    check_id = row.id
    db.close()
    return check_id


class CureTableTests(unittest.TestCase):
    def test_every_symptom_condition_has_advice_in_three_languages(self):
        data = cures.table()
        self.assertEqual(set(data["conditions"]), set(symptom_check.table()["conditions"]))
        for cid, entry in data["conditions"].items():
            for lang in ("en", "mr", "hi"):
                self.assertTrue(entry["ipm"][lang], f"{cid} {lang}")
                self.assertEqual(len(entry["ipm"][lang]), len(entry["ipm"]["en"]), f"{cid} {lang}")
            self.assertTrue(entry["ipm_pages"], cid)

    def test_every_option_is_registered_for_cotton_and_not_banned(self):
        """Cross-check against the CIB&RC label data (knowledge/pesticides.json)."""
        for cid in cures.table()["conditions"]:
            for option in cures.options_for(cid):
                for item in labels.check_pesticide(option["product"])["ingredients"]:
                    self.assertNotIn(item["status"], ("banned", "banned_except_export", "withdrawn", "refused"), f"{cid}: {option['product']}")
                    if option["type"] == "chemical":
                        self.assertEqual(item["status"], "registered_cotton", f"{cid}: {option['product']} -> {item['name']}")
                self.assertIn("ppqs.gov.in", option["url"])
                self.assertTrue(option["page"])

    def test_no_pyrethroids_for_sucking_pests(self):
        for cid in SUCKING_PESTS:
            for option in cures.options_for(cid):
                self.assertFalse(any(p in option["product"].lower() for p in PYRETHROIDS), option["product"])

    def test_old_book_treatments_no_longer_allowed_are_left_out(self):
        text = json.dumps(cures.table()["conditions"]).lower()
        for name in ("triazophos", "streptocycline", "streptomycin", "ethion"):
            self.assertNotIn(name, text)

    def test_leaf_curl_points_to_whitefly_and_is_not_a_cure(self):
        self.assertEqual(cures.options_for("curl_virus"), cures.options_for("whitefly_sooty_mould"))
        self.assertIn("whitefly", cures.table()["conditions"]["curl_virus"]["note"]["en"].lower())


class CureGateTests(unittest.TestCase):
    def test_locked_without_confirmation_but_ipm_always_shown(self):
        user_id = _farmer()
        body = client.get(f"/api/cures/{user_id}/grey_mildew", params={"lang": "mr"}).json()
        self.assertFalse(body["unlocked"])
        self.assertEqual(body["options"], [])
        self.assertEqual(body["registered_count"], 2)
        self.assertTrue(body["ipm"])
        self.assertIn("niphm.gov.in", body["ipm_source"]["url"])

    def test_unlocks_when_photo_and_description_agree(self):
        user_id = _farmer()
        combined = {"verdict": "agree", "condition": "curl_virus"}
        check_id = _check(user_id, combined_json=json.dumps(combined), top_condition="curl_virus", top_level="strong")
        body = client.get(f"/api/cures/{user_id}/curl_virus", params={"check_id": check_id}).json()
        self.assertEqual(body["unlock_reason"], "photo_and_description_agree")
        self.assertTrue(body["options"])
        # ...but only for the condition they agree on.
        other = client.get(f"/api/cures/{user_id}/grey_mildew", params={"check_id": check_id}).json()
        self.assertFalse(other["unlocked"])

    def test_disagreement_stays_locked(self):
        user_id = _farmer()
        check_id = _check(user_id, combined_json=json.dumps({"verdict": "photo_blind", "condition": None}),
                          top_condition="grey_mildew", top_level="strong")
        body = client.get(f"/api/cures/{user_id}/grey_mildew", params={"check_id": check_id}).json()
        self.assertFalse(body["unlocked"])

    def test_strong_match_for_a_pest_the_photo_cannot_see(self):
        user_id = _farmer()
        check_id = _check(user_id, top_condition="jassid_damage", top_level="strong")
        self.assertTrue(client.get(f"/api/cures/{user_id}/jassid_damage", params={"check_id": check_id}).json()["unlocked"])
        weak = _check(user_id, top_condition="jassid_damage", top_level="possible")
        self.assertFalse(client.get(f"/api/cures/{user_id}/jassid_damage", params={"check_id": weak}).json()["unlocked"])

    def test_expert_confirmation_unlocks(self):
        user_id = _farmer()
        db = SessionLocal()
        scan = Scan(user_id=user_id, prediction="curl_virus", confidence=0.9, model_version="test", is_demo=False)
        db.add(scan)
        db.flush()
        db.add(ExpertQuery(user_id=user_id, scan_id=scan.id, image_filename="x.jpg", status="answered", expert_label="bacterial_blight"))
        db.commit()
        scan_id = scan.id
        db.close()
        check_id = _check(user_id, scan_id=scan_id, top_condition="bacterial_blight", top_level="possible")
        body = client.get(f"/api/cures/{user_id}/bacterial_blight", params={"check_id": check_id}).json()
        self.assertEqual(body["unlock_reason"], "expert_confirmed")

    def test_someone_elses_check_does_not_unlock(self):
        owner, other = _farmer(), _farmer()
        check_id = _check(owner, top_condition="jassid_damage", top_level="strong")
        self.assertFalse(client.get(f"/api/cures/{other}/jassid_damage", params={"check_id": check_id}).json()["unlocked"])

    def test_modes(self):
        user_id = _farmer()
        with mock.patch.dict(os.environ, {"CURE_ADVICE": "always"}):
            self.assertEqual(client.get(f"/api/cures/{user_id}/alternaria_leaf_spot").json()["unlock_reason"], "demo")
        with mock.patch.dict(os.environ, {"CURE_ADVICE": "off"}):
            check_id = _check(user_id, top_condition="jassid_damage", top_level="strong")
            self.assertFalse(client.get(f"/api/cures/{user_id}/jassid_damage", params={"check_id": check_id}).json()["unlocked"])
        self.assertEqual(client.get(f"/api/cures/{user_id}/not_a_condition").status_code, 404)


if __name__ == "__main__":
    unittest.main()
