"""Landing page at / and teacher workspace at /app."""

import unittest

from fastapi.testclient import TestClient

from app.main import app


class LandingRoutesTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_landing_is_served_at_root(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response.headers["content-type"])
        body = response.text
        self.assertIn("ИИ-коуч для роста учителя после каждого урока", body)
        self.assertIn("/static/landing.css", body)
        self.assertIn("/static/landing.js", body)
        self.assertIn("/static/brand/chalkboard-hero.webp", body)
        self.assertIn('href="/app"', body)
        self.assertNotIn('id="analyze-form"', body)
        self.assertEqual(response.headers.get("cache-control"), "no-cache")

    def test_teacher_app_is_served_at_app(self):
        response = self.client.get("/app")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response.headers["content-type"])
        body = response.text
        self.assertIn('id="analyze-form"', body)
        self.assertIn("/static/app.js", body)
        self.assertIn('href="/"', body)
        self.assertEqual(response.headers.get("cache-control"), "no-cache")

    def test_landing_assets_and_health(self):
        for path, content in (
            ("/static/landing.css", "text/css"),
            ("/static/landing.js", "javascript"),
            ("/static/brand/chalkboard-hero.webp", "image/webp"),
        ):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            self.assertIn(content, response.headers["content-type"], path)
            self.assertGreater(len(response.content), 100, path)

        health = self.client.get("/api/health")
        self.assertEqual(health.status_code, 200)
        self.assertTrue(health.json()["ok"])


if __name__ == "__main__":
    unittest.main()
