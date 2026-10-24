"""
Tests for the pest outbreak map.

Run from backend/:  python -m unittest discover tests -v
"""
import unittest
from datetime import date, timedelta
from unittest import mock

import tests  # noqa: F401 -- test database and settings, before the app is imported
from fastapi.testclient import TestClient

from main import app
from services import weather

client = TestClient(app)
TODAY = date.today()
NO_WEATHER = mock.patch.object(weather, "farm_weather", side_effect=weather.WeatherError("offline"))
NO_GEOCODE = mock.patch.object(weather, "geocode", return_value={"latitude": 20.0, "longitude": 78.0})


def _farmer(mobile: str, district: str, state: str = "Maharashtra") -> str:
    user_id = client.post("/api/auth/pin/register", json={"mobile": mobile, "pin": "4321"}).json()["user_id"]
    client.post(f"/api/farmer/{user_id}/profile", json={"state": state, "district": district, "sowing_date": "2026-06-20"})
    return user_id


def _count(user_id: str, kind: str, count: float, days_ago: int = 1):
    client.post(f"/api/pests/{user_id}/observations", json={
        "kind": kind, "count": count, "observed_on": (TODAY - timedelta(days=days_ago)).isoformat(),
    })


class OutbreakTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = _farmer("9400000001", "Jalgaon")
        cls.b = _farmer("9400000002", "jalgaon ")
        cls.c = _farmer("9400000003", "Buldhana")
        cls.gujarat = _farmer("9400000004", "Rajkot", state="Gujarat")
        with NO_WEATHER:
            _count(cls.a, "pbw_trap", 9)              # above ETL 8
            _count(cls.a, "pbw_trap", 2, days_ago=3)  # older: ignored, latest wins
            _count(cls.b, "whitefly", 5)              # near ETL 8
            _count(cls.c, "jassid", 0.5)              # low
            _count(cls.c, "pbw_trap", 20, days_ago=30)  # too old

    def _map(self, user_id):
        with NO_GEOCODE:
            return client.get(f"/api/outbreaks/{user_id}").json()

    def test_district_totals(self):
        body = self._map(self.a)
        districts = {d["district"]: d for d in body["districts"] if d["district"] in ("Jalgaon", "Buldhana")}
        jalgaon, buldhana = districts["Jalgaon"], districts["Buldhana"]
        self.assertEqual(jalgaon["farms"], 2)
        self.assertEqual(jalgaon["pests"]["pink_bollworm"], {"above": 1, "near": 0, "level": "high"})
        self.assertEqual(jalgaon["pests"]["whitefly"], {"above": 0, "near": 1, "level": "medium"})
        self.assertEqual(jalgaon["level"], "high")
        self.assertEqual(buldhana["level"], "low")
        self.assertEqual(jalgaon["location"], {"latitude": 20.0, "longitude": 78.0})
        self.assertEqual(body["my_district"], "Jalgaon")
        self.assertNotIn("user_id", str(body))  # no farm-level data

    def test_other_states_not_mapped(self):
        body = self._map(self.gujarat)
        self.assertFalse(body["available_here"])
        self.assertNotIn("Rajkot", [d["district"] for d in body["districts"]])

    def test_neighbour_gets_outbreak_notification(self):
        with NO_WEATHER:
            items = client.get(f"/api/notifications/{self.b}").json()["items"]
            own = client.get(f"/api/notifications/{self.a}").json()["items"]
        self.assertEqual([i["params"]["pest"] for i in items if i["kind"] == "outbreak_nearby"], ["pink_bollworm"])
        self.assertFalse([i for i in own if i["kind"] == "outbreak_nearby"])  # own count isn't "nearby"


if __name__ == "__main__":
    unittest.main()
