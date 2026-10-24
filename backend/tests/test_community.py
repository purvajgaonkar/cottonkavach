"""
Tests for community live updates and moderation.

Run from backend/:  python -m unittest discover tests -v
"""
import datetime
import os
import unittest
from unittest import mock

import tests  # noqa: F401 -- test database and settings, before the app is imported
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
CODE = {"X-Moderator-Code": "mod-secret"}
MODERATOR = mock.patch.dict(os.environ, {"MODERATOR_ACCESS_CODE": "mod-secret"})
_mobiles = iter(range(9520000000, 9530000000))


def _farmer(mobile: str, district: str = "Washim") -> str:
    user_id = client.post("/api/auth/pin/register", json={"mobile": mobile, "pin": "4321"}).json()["user_id"]
    client.post(f"/api/farmer/{user_id}/profile", json={"name": "Test Farmer", "state": "Maharashtra", "district": district})
    return user_id


def _post(user_id: str, body: str) -> dict:
    return client.post("/api/community/posts", data={"user_id": user_id, "topic": "general", "body": body}).json()


class LiveUpdateTests(unittest.TestCase):
    def test_new_count_counts_only_others_newer_posts(self):
        me, other = _farmer("9500000001"), _farmer("9500000002")
        since = datetime.datetime.now(datetime.timezone.utc).isoformat()
        _post(other, "New post from a neighbour")
        _post(me, "My own post")
        count = client.get("/api/community/posts/new-count", params={"user_id": me, "since": since}).json()["count"]
        self.assertEqual(count, 1)
        far = _farmer("9500000003", district="Nagpur")
        self.assertEqual(client.get("/api/community/posts/new-count", params={"user_id": far, "since": since}).json()["count"], 0)


class ModerationTests(unittest.TestCase):
    def setUp(self):
        self.author = _farmer(str(next(_mobiles)))

    def _report(self, post_id: str, times: int):
        for i in range(times):
            reporter = _farmer(str(next(_mobiles)))
            client.post(f"/api/community/posts/{post_id}/report", json={"user_id": reporter, "reason": "selling"})

    def test_requires_code(self):
        with MODERATOR:
            self.assertEqual(client.get("/api/community/moderation/posts").status_code, 401)
            self.assertEqual(client.get("/api/community/moderation/posts", headers={"X-Moderator-Code": "wrong"}).status_code, 401)
        with mock.patch.dict(os.environ, {"MODERATOR_ACCESS_CODE": "", "EXPERT_ACCESS_CODE": ""}):
            self.assertEqual(client.get("/api/community/moderation/posts", headers=CODE).status_code, 503)

    def test_reported_post_kept_then_reported_again(self):
        post = _post(self.author, "Buy my seeds cheap, call me")
        self._report(post["id"], 3)  # auto-hidden after 3 reports
        with MODERATOR:
            queue = client.get("/api/community/moderation/posts", headers=CODE).json()
            item = next(p for p in queue if p["id"] == post["id"])
            self.assertEqual(item["report_reasons"], {"selling": 3})
            self.assertTrue(item["hidden"])

            client.post(f"/api/community/moderation/posts/{post['id']}", headers=CODE, json={"action": "keep"})
            queue = client.get("/api/community/moderation/posts", headers=CODE).json()
            self.assertNotIn(post["id"], [p["id"] for p in queue])

            self._report(post["id"], 1)
            queue = client.get("/api/community/moderation/posts", headers=CODE).json()
            self.assertIn(post["id"], [p["id"] for p in queue])  # new report after "keep" comes back

        viewer = _farmer("9530000001")
        self.assertEqual(client.get(f"/api/community/posts/{post['id']}", params={"user_id": viewer}).status_code, 200)

    def test_hide_and_delete(self):
        post = _post(self.author, "Rude words")
        viewer = _farmer("9530000002")
        with MODERATOR:
            client.post(f"/api/community/moderation/posts/{post['id']}", headers=CODE, json={"action": "hide"})
            hidden = client.get("/api/community/moderation/posts", params={"status": "hidden"}, headers=CODE).json()
            self.assertIn(post["id"], [p["id"] for p in hidden])
            self.assertEqual(client.get(f"/api/community/posts/{post['id']}", params={"user_id": viewer}).status_code, 404)

            client.post(f"/api/community/moderation/posts/{post['id']}", headers=CODE, json={"action": "delete"})
            self.assertEqual(client.get(f"/api/community/posts/{post['id']}", params={"user_id": self.author}).status_code, 404)
            bad = client.post(f"/api/community/moderation/posts/{post['id']}", headers=CODE, json={"action": "ban"})
            self.assertEqual(bad.status_code, 422)


if __name__ == "__main__":
    unittest.main()
