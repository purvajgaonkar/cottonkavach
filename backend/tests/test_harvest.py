"""
Tests for the yield estimate and selling help.

Run from backend/:  python -m unittest discover tests -v
"""
import unittest
from datetime import date, timedelta
from unittest import mock

import tests  # noqa: F401 -- test database and settings, before the app is imported
from fastapi.testclient import TestClient

from database.db import SessionLocal
from main import app
from market.models import MandiPrice
from market.services import msp
from models.models import FarmerProfile
from services import selling, yield_estimate
from services.sahayak import tools

client = TestClient(app)


def _new_farmer(mobile: str, acres: float | None = 5) -> str:
    user_id = client.post("/api/auth/pin/register", json={"mobile": mobile, "pin": "4321"}).json()["user_id"]
    client.post(f"/api/farmer/{user_id}/profile", json={
        "name": "Test Farmer", "state": "Maharashtra", "district": "Yavatmal",
        "farm_size_acres": acres, "sowing_date": "2026-06-20",
    })
    return user_id


class YieldMathTests(unittest.TestCase):
    def test_plants_per_acre_from_spacing(self):
        # 90 cm x 60 cm = 0.54 m2 per plant -> 4046.86 / 0.54 = 7494 plants
        self.assertEqual(yield_estimate.plants_per_acre(90, 60), 7494)
        self.assertEqual(yield_estimate.plants_per_acre(90, 60, gap_percent=10), 6745)

    def test_estimate_uses_4_to_5_g_bolls_by_default(self):
        result = yield_estimate.estimate(90, 60, bolls_per_plant=30, acres=2)
        # 7494 x 30 = 224,820 bolls; x 4 g = 9.0 q, x 5 g = 11.2 q per acre
        self.assertEqual(result["quintals_per_acre"], [9.0, 11.2])
        self.assertEqual(result["quintals_total"], [18.0, 22.5])
        self.assertFalse(result["boll_weight_measured"])

    def test_measured_boll_weight_gives_narrow_range(self):
        result = yield_estimate.estimate(90, 60, bolls_per_plant=30, boll_weight_g=4.5)
        self.assertEqual(result["boll_weight_g"], [4.05, 4.95])
        self.assertTrue(result["boll_weight_measured"])
        self.assertIsNone(result["quintals_total"])


class StorageMathTests(unittest.TestCase):
    def test_break_even_adds_rent_handling_and_interest(self):
        result = selling.storage_check(
            price_now=7500, months=3, rent_per_quintal_month=10, handling_per_quintal=50,
            interest_percent_year=8, quintals=20,
        )
        # rent 30 + handling 50 + interest 7500 x 8% x 3/12 = 150 -> 230 per quintal
        self.assertEqual(result["cost_per_quintal"], {"rent": 30, "handling": 50, "interest": 150, "total": 230})
        self.assertEqual(result["break_even_price"], 7730)
        self.assertEqual(result["rise_needed_percent"], 3.1)
        self.assertEqual(result["cost_total"], 4600)

    def test_storage_check_endpoint_validates(self):
        ok = client.post("/api/harvest/storage-check", json={"price_now": 7000, "months": 2})
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.json()["break_even_price"], 7000)
        self.assertEqual(client.post("/api/harvest/storage-check", json={"price_now": 7000, "months": 0}).status_code, 422)


class YieldApiTests(unittest.TestCase):
    def test_save_list_and_delete_estimate(self):
        user_id = _new_farmer("9100000001", acres=5)
        response = client.post(f"/api/harvest/{user_id}/yield", json={
            "row_spacing_cm": 90, "plant_spacing_cm": 60, "bolls_per_plant": 30,
        })
        self.assertEqual(response.status_code, 201)
        saved = response.json()
        self.assertEqual(saved["acres"], 5)  # taken from the profile
        self.assertEqual(saved["quintals_total"], [45.0, 56.2])
        self.assertIsNotNone(saved["crop_stage"])  # stage at the time of counting is kept

        listing = client.get(f"/api/harvest/{user_id}/yield").json()
        self.assertEqual(len(listing["estimates"]), 1)
        self.assertEqual(listing["acres"], 5)

        client.delete(f"/api/harvest/{user_id}/yield/{saved['id']}")
        self.assertEqual(client.get(f"/api/harvest/{user_id}/yield").json()["estimates"], [])

    def test_rejects_impossible_counts(self):
        user_id = _new_farmer("9100000002")
        bad = {"row_spacing_cm": 90, "plant_spacing_cm": 60, "bolls_per_plant": 0}
        self.assertEqual(client.post(f"/api/harvest/{user_id}/yield", json=bad).status_code, 422)
        self.assertEqual(client.post("/api/harvest/nobody/yield", json={**bad, "bolls_per_plant": 20}).status_code, 404)


class SellingApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db = SessionLocal()
        today = date.today()
        rows = [
            ("Yavatmal", "Yavatmal", 7400), ("Wani", "Yavatmal", 7550), ("Akola", "Akola", 7800),
        ]
        for market, district, price in rows:
            db.add(MandiPrice(arrival_date=today - timedelta(days=1), state="Maharashtra", district=district,
                              market=market, commodity="Cotton", modal_price=price))
        # Older prices for the 90-day range, and one too old to count as "latest".
        db.add(MandiPrice(arrival_date=today - timedelta(days=40), state="Maharashtra", district="Akola",
                          market="Akola", commodity="Cotton", modal_price=7100))
        db.add(MandiPrice(arrival_date=today - timedelta(days=30), state="Maharashtra", district="Amravati",
                          market="Amravati", commodity="Cotton", modal_price=9000))
        db.commit()
        db.close()

    def test_overview_puts_my_district_first_and_finds_best(self):
        user_id = _new_farmer("9100000003")
        client.post(f"/api/harvest/{user_id}/yield", json={"row_spacing_cm": 90, "plant_spacing_cm": 60, "bolls_per_plant": 30})
        with mock.patch.object(msp, "get_msp", return_value={"msp": 7710, "season": "2025-26"}):
            body = client.get(f"/api/harvest/{user_id}/selling").json()

        self.assertEqual([m["market"] for m in body["markets"]][:3], ["Wani", "Yavatmal", "Akola"])
        self.assertNotIn("Amravati", [m["market"] for m in body["markets"]])  # 30 days old
        self.assertEqual(body["best"]["market"], "Akola")
        self.assertEqual(body["price_range"], {"days": 90, "low": 7100.0, "high": 7800.0, "points": 2})
        self.assertEqual(body["msp"]["price"], 7710)
        self.assertEqual(body["estimate"]["quintals_total"], [45.0, 56.2])
        self.assertEqual(body["cci"], {"full_msp_max_moisture": 8, "max_moisture": 12})

    def test_overview_without_msp_or_estimate(self):
        user_id = _new_farmer("9100000004")
        with mock.patch.object(msp, "get_msp", side_effect=msp.MspUnavailable("down")):
            body = client.get(f"/api/harvest/{user_id}/selling").json()
        self.assertIsNone(body["msp"])
        self.assertIsNone(body["estimate"])


class AssistantToolTests(unittest.TestCase):
    def test_kapas_sahayak_reads_the_latest_estimate(self):
        user_id = _new_farmer("9100000005", acres=2)
        db = SessionLocal()
        ctx = tools.Context(db=db, user_id=user_id, lang="en", citations=tools.Citations(),
                            profile=db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first())
        self.assertIsNone(tools.run(ctx, "get_my_yield_estimate", {})["estimate"])

        client.post(f"/api/harvest/{user_id}/yield", json={"row_spacing_cm": 90, "plant_spacing_cm": 60, "bolls_per_plant": 30})
        result = tools.run(ctx, "get_my_yield_estimate", {})
        self.assertEqual(result["quintals_total"], [18.0, 22.5])
        self.assertIn(result["id"], ctx.citations.sources)
        db.close()


if __name__ == "__main__":
    unittest.main()
