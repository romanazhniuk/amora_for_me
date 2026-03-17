from __future__ import annotations

from rest_framework.test import APITestCase


class AuthAndSurveyFlowTests(APITestCase):
    def test_register_login_me_and_submit_survey(self) -> None:
        # register
        r = self.client.post("/auth/register", {"email": "a@example.com", "password": "password123"}, format="json")
        self.assertEqual(r.status_code, 201, r.content)

        # login
        r = self.client.post("/auth/login", {"email": "a@example.com", "password": "password123"}, format="json")
        self.assertEqual(r.status_code, 200, r.content)
        token = r.json()["access_token"]

        # me
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        r = self.client.get("/users/me")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(r.json()["email"], "a@example.com")

        # questions
        self.client.credentials()
        r = self.client.get("/survey/questions", {"group": "teen"})
        self.assertEqual(r.status_code, 200, r.content)
        qs = r.json()["questions"]
        self.assertEqual(len(qs), 5)

        # submit
        answers = {q["id"]: q["options"][0]["id"] for q in qs}
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        r = self.client.post("/survey/submit", {"group": "teen", "answers": answers}, format="json")
        self.assertEqual(r.status_code, 200, r.content)
        body = r.json()
        self.assertEqual(body["group"], "teen")
        self.assertIn("state", body)
        self.assertIsInstance(body["advice"], list)

