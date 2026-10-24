"""
Tests for sign-in tokens: a farmer's data needs that farmer's token.

Run from backend/:  python -m unittest discover tests -v
"""
import os
import unittest
from unittest import mock

import tests  # noqa: F401 -- test database and settings, before the app is imported
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
AUTH_ON = mock.patch.dict(os.environ, {"AUTH_REQUIRED": "true"})


def _sign_up(mobile: str) -> tuple[str, str]:
    body = client.post("/api/auth/pin/register", json={"mobile": mobile, "pin": "4321"}).json()
    return body["user_id"], body["token"]


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


class SessionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.me, cls.my_token = _sign_up("9600000001")
        cls.other, cls.other_token = _sign_up("9600000002")
        client.post(f"/api/farmer/{cls.me}/profile", json={"name": "Asha", "state": "Maharashtra", "district": "Akola"})

    def test_sign_in_returns_a_new_token_each_time(self):
        first = client.post("/api/auth/pin/login", json={"mobile": "9600000001", "pin": "4321"}).json()["token"]
        second = client.post("/api/auth/pin/login", json={"mobile": "9600000001", "pin": "4321"}).json()["token"]
        self.assertGreater(len(first), 30)
        self.assertNotEqual(first, second)

    def test_path_user_id_needs_own_token(self):
        with AUTH_ON:
            self.assertEqual(client.get(f"/api/farmer/{self.me}/profile").status_code, 401)
            self.assertEqual(client.get(f"/api/farmer/{self.me}/profile", headers=_auth("made-up")).status_code, 401)
            self.assertEqual(client.get(f"/api/farmer/{self.me}/profile", headers=_auth(self.other_token)).status_code, 403)
            self.assertEqual(client.get(f"/api/farmer/{self.me}/profile", headers=_auth(self.my_token)).status_code, 200)

    def test_query_and_body_user_id_checked(self):
        with AUTH_ON:
            feed = client.get("/api/community/posts", params={"user_id": self.me}, headers=_auth(self.other_token))
            self.assertEqual(feed.status_code, 403)
            post = client.post("/api/community/posts", data={"user_id": self.me, "body": "hello"}, headers=_auth(self.other_token))
            self.assertEqual(post.status_code, 403)  # can't post as someone else (form body)
            mine = client.post("/api/community/posts", data={"user_id": self.me, "body": "hello"}, headers=_auth(self.my_token))
            self.assertEqual(mine.status_code, 201)
            like = client.post(f"/api/community/posts/{mine.json()['id']}/like", json={"user_id": self.me}, headers=_auth(self.other_token))
            self.assertEqual(like.status_code, 403)  # JSON body

    def test_token_in_query_for_photo_links(self):
        with AUTH_ON:
            response = client.get(f"/api/claims/{self.me}", params={"token": self.my_token})
            self.assertEqual(response.status_code, 200)

    def test_public_endpoints_need_no_token(self):
        with AUTH_ON:
            self.assertEqual(client.post("/api/labels/seed", json={"text": "RCH 659 BG-II"}).status_code, 200)
            self.assertEqual(client.get("/api/auth/config").status_code, 200)

    def test_logout_ends_the_session(self):
        _, token = _sign_up("9600000003")
        user_id = client.post("/api/auth/pin/login", json={"mobile": "9600000003", "pin": "4321"}).json()["user_id"]
        with AUTH_ON:
            self.assertEqual(client.get(f"/api/schemes/{user_id}", headers=_auth(token)).status_code, 200)
            client.post("/api/auth/logout", headers=_auth(token))
            self.assertEqual(client.get(f"/api/schemes/{user_id}", headers=_auth(token)).status_code, 401)

    def test_only_a_hash_is_stored(self):
        from database.db import SessionLocal
        from models.models import UserSession

        db = SessionLocal()
        stored = [s.token_hash for s in db.query(UserSession).filter(UserSession.user_id == self.me)]
        db.close()
        self.assertTrue(stored)
        self.assertNotIn(self.my_token, stored)


if __name__ == "__main__":
    unittest.main()
