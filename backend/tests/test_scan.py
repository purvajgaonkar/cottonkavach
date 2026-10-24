"""
Tests for disease detection with CottonNet.

Run from backend/:  python -m unittest discover tests -v

The model tests load the real checkpoint (ml/final_cottonnet.pt); the API
test uses demo mode (USE_MOCK_MODEL=true, set in tests/__init__.py).
"""
import io
import json
import os
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import tests  # noqa: F401 -- test database and settings, before the app is imported
from fastapi.testclient import TestClient
from PIL import Image

from database.db import SessionLocal
from main import app
from models.models import Scan
from services import disease_detection

client = TestClient(app)
LEAF = Path(__file__).parent / "fixtures" / "leaf_bacterial_blight.jpg"


def _png(array: np.ndarray) -> bytes:
    out = io.BytesIO()
    Image.fromarray(array.astype(np.uint8)).save(out, format="PNG")
    return out.getvalue()


class CottonNetModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with mock.patch.dict(os.environ, {"USE_MOCK_MODEL": "false", "MODEL_DEVICE": "cpu"}):
            disease_detection.load_models()

    def predict(self, data: bytes) -> dict:
        with mock.patch.dict(os.environ, {"USE_MOCK_MODEL": "false"}):
            return disease_detection.predict(data)

    def test_loads_the_research_checkpoint(self):
        model = disease_detection._state["model"]
        self.assertAlmostEqual(sum(p.numel() for p in model.parameters()) / 1e6, 7.92, places=2)
        self.assertEqual(len(disease_detection._state["classes"]), 5)

    def test_leaf_photo_gets_a_disease_name(self):
        result = self.predict(LEAF.read_bytes())
        # Same answer as CottonNet_Test_v2.ipynb gave for this photo (bb2.jpg): bacterial blight, 100 %.
        self.assertEqual(result["prediction"], "bacterial_blight")
        self.assertEqual(result["health"], "unhealthy")
        self.assertGreater(result["confidence"], 0.95)
        self.assertEqual(len(result["top"]), 3)
        self.assertAlmostEqual(sum(t["probability"] for t in result["top"]), 1.0, delta=0.05)
        self.assertIsNone(result["reject_reason"])
        self.assertFalse(result["is_demo"])

    def test_unusable_photos_are_refused(self):
        dark = self.predict(_png(np.full((400, 400, 3), 8)))
        self.assertEqual((dark["prediction"], dark["reject_reason"]), ("retake", "too_dark"))
        flat = self.predict(_png(np.full((400, 400, 3), 128)))
        self.assertEqual((flat["prediction"], flat["reject_reason"]), ("retake", "no_structure"))
        noise = self.predict(_png(np.random.default_rng(0).normal(128, 40, (400, 400, 3)).clip(0, 255)))
        self.assertEqual(noise["prediction"], "retake")
        self.assertIsNone(noise["health"])

    def test_not_an_image(self):
        with self.assertRaises(ValueError):
            self.predict(b"not an image")


class ScanApiTests(unittest.TestCase):
    def test_scan_is_saved_and_listed(self):
        user_id = client.post("/api/auth/pin/register", json={"mobile": "9700000001", "pin": "4321"}).json()["user_id"]
        client.post(f"/api/farmer/{user_id}/profile", json={"state": "Maharashtra", "district": "Akola"})
        response = client.post(
            "/api/predict",
            data={"user_id": user_id},
            files={"image": ("leaf.jpg", LEAF.read_bytes(), "image/jpeg")},
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["model"]["name"], "CottonNet")
        self.assertTrue(body["is_demo"])  # tests run in demo mode
        self.assertIn(body["prediction"], disease_detection.CLASS_KEYS.values())

        db = SessionLocal()
        scan = db.query(Scan).filter(Scan.id == body["scan_id"]).one()
        self.assertEqual(json.loads(scan.top_json)[0]["label"], body["prediction"])
        db.close()

        history = client.get(f"/api/farmer/{user_id}/scans").json()["scans"]
        self.assertEqual(history[0]["prediction"], body["prediction"])

    def test_region_rule_still_applies(self):
        user_id = client.post("/api/auth/pin/register", json={"mobile": "9700000002", "pin": "4321"}).json()["user_id"]
        client.post(f"/api/farmer/{user_id}/profile", json={"state": "Gujarat", "district": "Rajkot"})
        response = client.post(
            "/api/predict", data={"user_id": user_id}, files={"image": ("leaf.jpg", LEAF.read_bytes(), "image/jpeg")}
        )
        self.assertEqual(response.status_code, 403)


if __name__ == "__main__":
    unittest.main()
