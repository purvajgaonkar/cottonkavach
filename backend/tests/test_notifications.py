"""
Tests for notifications.

Run from backend/:  python -m unittest discover tests -v
"""
import datetime
import unittest
from datetime import date, timedelta
from unittest import mock

import tests  # noqa: F401 -- test database and settings, before the app is imported
from fastapi.testclient import TestClient

from database.db import SessionLocal
from main import app
from market.models import MandiPrice
from models.models import CropClaim
from services import weather

client = TestClient(app)

NO_WEATHER = mock.patch.object(weather, "farm_weather", side_effect=weather.WeatherError("offline"))


def _new_farmer(mobile: str, state: str = "Maharashtra") -> str:
    user_id = client.post("/api/auth/pin/register", json={"mobile": mobile, "pin": "4321"}).json()["user_id"]
    client.post(f"/api/farmer/{user_id}/profile", json={
        "name": "Test Farmer", "state": state, "district": "Wardha", "farm_size_acres": 3, "sowing_date": "2026-06-20",
    })
    return user_id


def _kinds(user_id: str) -> dict[str, list[dict]]:
    body = client.get(f"/api/notifications/{user_id}").json()
    kinds: dict[str, list[dict]] = {}
    for item in body["items"]:
        kinds.setdefault(item["kind"], []).append(item)
    return kinds


class NotificationTests(unittest.TestCase):
    def test_tasks_today_and_overdue_but_not_done_or_old(self):
        user_id = _new_farmer("9200000001")
        today = date.today()
        for title, day in [("Spray neem", today), ("Weeding", today - timedelta(days=2)), ("Old", today - timedelta(days=10))]:
            client.post(f"/api/calendar/{user_id}", json={"title": title, "task_date": day.isoformat()})
        done = client.post(f"/api/calendar/{user_id}", json={"title": "Done one", "task_date": today.isoformat()}).json()
        task_id = done[0]["id"] if isinstance(done, list) else done["id"]
        client.patch(f"/api/calendar/{user_id}/{task_id}", json={"done": True})

        with NO_WEATHER:
            kinds = _kinds(user_id)
        self.assertEqual([i["params"]["title"] for i in kinds["task_today"]], ["Spray neem"])
        self.assertEqual([i["params"]["title"] for i in kinds["task_overdue"]], ["Weeding"])

    def test_claim_deadline_only_in_last_24_hours(self):
        user_id = _new_farmer("9200000002")
        db = SessionLocal()
        now = datetime.datetime.now()
        db.add(CropClaim(user_id=user_id, cause="hail", noticed_at=now - timedelta(hours=60)))  # 12 h left
        db.add(CropClaim(user_id=user_id, cause="flood", noticed_at=now - timedelta(hours=10)))  # 62 h left
        db.add(CropClaim(user_id=user_id, cause="fire", noticed_at=now - timedelta(hours=60), reported=True))
        db.commit()
        db.close()

        with NO_WEATHER:
            claims = _kinds(user_id)["claim_deadline"]
        self.assertEqual([c["params"]["cause"] for c in claims], ["hail"])
        self.assertIn(claims[0]["params"]["hours"], (11, 12))

    def test_weather_alerts_for_next_three_days(self):
        user_id = _new_farmer("9200000003")
        today = date.today()
        fake = {"daily": [], "alerts": [
            {"type": "heavy_rain", "date": (today + timedelta(days=1)).isoformat(), "value": 80},
            {"type": "heat", "date": (today + timedelta(days=5)).isoformat(), "value": 42},
        ]}
        with mock.patch.object(weather, "farm_weather", return_value=fake):
            items = _kinds(user_id)["weather"]
        self.assertEqual([i["params"]["type"] for i in items], ["heavy_rain"])

    def test_price_alert_and_community_reply(self):
        user_id = _new_farmer("9200000004")
        other = _new_farmer("9200000005")
        db = SessionLocal()
        db.add(MandiPrice(arrival_date=date.today(), state="Maharashtra", district="Wardha", market="Hinganghat",
                          commodity="Cotton", modal_price=8600))
        db.commit()
        db.close()
        client.post(f"/api/alerts/{user_id}", json={"state": "Maharashtra", "kind": "above_target", "target_price": 8500})

        post = client.post("/api/community/posts", data={"user_id": user_id, "topic": "crop", "body": "Leaves turning red?"}).json()
        client.post(f"/api/community/posts/{post['id']}/replies", json={"user_id": other, "body": "Check for jassids under the leaves."})
        client.post(f"/api/community/posts/{post['id']}/replies", json={"user_id": user_id, "body": "Thanks"})

        with NO_WEATHER:
            kinds = _kinds(user_id)
        self.assertEqual(kinds["price_alert"][0]["params"]["market"], "Hinganghat")
        self.assertEqual(len(kinds["community_reply"]), 1)  # own reply not notified
        self.assertIn("bulletin", kinds)

    def test_mark_seen(self):
        user_id = _new_farmer("9200000006")
        client.post(f"/api/calendar/{user_id}", json={"title": "Check traps", "task_date": date.today().isoformat()})
        with NO_WEATHER:
            body = client.get(f"/api/notifications/{user_id}").json()
            self.assertEqual(body["unseen"], len(body["items"]))
            keys = [i["key"] for i in body["items"]]
            self.assertEqual(client.post(f"/api/notifications/{user_id}/seen", json={"keys": keys + keys}).json()["marked"], len(keys))
            self.assertEqual(client.post(f"/api/notifications/{user_id}/seen", json={"keys": keys}).json()["marked"], 0)
            after = client.get(f"/api/notifications/{user_id}").json()
        self.assertEqual(after["unseen"], 0)
        self.assertTrue(all(i["seen"] for i in after["items"]))


if __name__ == "__main__":
    unittest.main()
