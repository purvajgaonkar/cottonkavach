"""
Tests for the pesticide and seed label check (uses knowledge/pesticides.json).

Run from backend/:  python -m unittest discover tests -v
"""
import unittest

import tests  # noqa: F401 -- test database and settings, before the app is imported
from fastapi.testclient import TestClient

from main import app
from services import labels

client = TestClient(app)


def _statuses(text: str) -> list[tuple[str, str]]:
    body = client.post("/api/labels/pesticide", json={"text": text}).json()
    return [(i["name"], i["status"]) for i in body["ingredients"]]


class PesticideLabelTests(unittest.TestCase):
    def test_registered_for_cotton(self):
        self.assertEqual(_statuses("Imidacloprid 17.8% SL"), [("Imidacloprid", "registered_cotton")])

    def test_combination_product_checks_each_ingredient(self):
        self.assertEqual(
            _statuses("Pyriproxyfen 5% + Fenpropathrin 15% EC"),
            [("Pyriproxyfen", "registered_cotton"), ("Fenpropathrin", "registered_cotton")],
        )

    def test_banned_including_spelling_variants(self):
        self.assertEqual(_statuses("Endosulfan 35 EC"), [("Endosulfan", "banned")])
        self.assertEqual(_statuses("Phorate 10 G"), [("Phorate", "banned")])
        self.assertEqual(_statuses("DDVP dichlorvos 76 EC"), [("Dichlorvos", "banned")])

    def test_restricted_note_for_cotton(self):
        result = client.post("/api/labels/pesticide", json={"text": "Monocrotophos 36% SL"}).json()["ingredients"][0]
        self.assertTrue(result["restricted"]["affects_cotton"])
        self.assertIn("36% SL", result["restricted"]["note"])

    def test_not_registered_for_cotton(self):
        # Glyphosate is registered, but not for use on the cotton crop.
        self.assertEqual(_statuses("Glyphosate 41% SL"), [("Glyphosate", "registered_other_crops")])

    def test_unknown_and_spelling(self):
        self.assertEqual(_statuses("Xyzabc 10 EC")[0][1], "not_found")
        self.assertEqual(labels._key("Chlorpyriphos"), labels._key("Chlorpyrifos"))

    def test_source_and_no_doses(self):
        body = client.post("/api/labels/pesticide", json={"text": "Acephate 75 SP"}).json()
        self.assertIn("ppqs.gov.in", body["source"]["url"])
        self.assertNotIn("dose", str(body).lower())


class SeedLabelTests(unittest.TestCase):
    def test_flags_herbicide_tolerant_seed(self):
        for text in ["Super Kapas HTBt 659", "BG-III hybrid", "Herbicide tolerant Bt cotton", "Roundup Ready Flex"]:
            self.assertTrue(client.post("/api/labels/seed", json={"text": text}).json()["illegal_ht"], text)

    def test_normal_bt_seed_not_flagged(self):
        self.assertFalse(client.post("/api/labels/seed", json={"text": "RCH 659 BG-II, Lot 23-114"}).json()["illegal_ht"])


if __name__ == "__main__":
    unittest.main()
