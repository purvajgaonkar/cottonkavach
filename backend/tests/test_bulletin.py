"""
Tests for the weekly voice bulletin.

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
from services import bulletin, weather

client = TestClient(app)

TODAY = date.today()
FAKE_WEATHER = {
    "daily": [{"rain_mm": rain, "temp_max": temp} for rain, temp in [(0, 33), (12, 31), (3, 30), (0, 34), (0, 35), (0, 36), (0, 35)]],
    "spray": [
        {"date": TODAY.isoformat(), "windows": [{"start": "06:00", "end": "10:00"}]},
        {"date": (TODAY + timedelta(days=1)).isoformat(), "windows": []},
        {"date": (TODAY + timedelta(days=2)).isoformat(), "windows": [{"start": "07:00", "end": "11:00"}]},
    ],
    "alerts": [{"type": "heavy_rain", "date": (TODAY + timedelta(days=1)).isoformat(), "value": 70}],
}


def _new_farmer(mobile: str, state: str = "Maharashtra", district: str = "Akola") -> str:
    user_id = client.post("/api/auth/pin/register", json={"mobile": mobile, "pin": "4321"}).json()["user_id"]
    client.post(f"/api/farmer/{user_id}/profile", json={
        "name": "Ramesh", "state": state, "district": district, "sowing_date": (TODAY - timedelta(days=70)).isoformat(),
    })
    return user_id


class BulletinTests(unittest.TestCase):
    def test_bulletin_sections(self):
        user_id = _new_farmer("9300000001")
        db = SessionLocal()
        for days_ago, price in [(1, 6900), (8, 6600)]:
            db.add(MandiPrice(arrival_date=TODAY - timedelta(days=days_ago), state="Maharashtra", district="Akola",
                              market="Akola Bulletin", commodity="Cotton", modal_price=price))
        db.commit()
        db.close()
        client.post(f"/api/calendar/{user_id}", json={"title": "Install traps", "task_date": (TODAY + timedelta(days=2)).isoformat()})

        with mock.patch.object(weather, "farm_weather", return_value=FAKE_WEATHER):
            body = client.get(f"/api/bulletin/{user_id}").json()

        self.assertEqual(body["key"], f"bulletin:{bulletin.week_key(TODAY)}")
        self.assertEqual(body["stage"]["stage"], "flowering")
        self.assertEqual(body["stage"]["das"], 70)
        self.assertEqual(body["weather"]["rain_mm"], 15)
        self.assertEqual(body["weather"]["rainy_days"], 2)
        self.assertEqual(body["weather"]["max_temp"], 36)
        self.assertEqual(len(body["weather"]["spray_days"]), 2)
        self.assertEqual(body["weather"]["alerts"][0]["type"], "heavy_rain")
        self.assertEqual(body["price"], {"market": "Akola Bulletin", "price": 6900.0,
                                         "date": (TODAY - timedelta(days=1)).isoformat(), "change": 300})
        self.assertEqual([t["title"] for t in body["tasks"]], ["Install traps"])
        self.assertIsInstance(body["pests"], list)  # Maharashtra: pest section present

    def test_outside_maharashtra_and_offline_weather(self):
        user_id = _new_farmer("9300000002", state="Gujarat", district="Rajkot")
        with mock.patch.object(weather, "farm_weather", side_effect=weather.WeatherError("offline")):
            body = client.get(f"/api/bulletin/{user_id}").json()
        self.assertIsNone(body["pests"])
        self.assertIsNone(body["weather"])
        self.assertTrue(body["profile"])


if __name__ == "__main__":
    unittest.main()
