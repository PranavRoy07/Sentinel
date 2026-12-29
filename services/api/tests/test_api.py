from __future__ import annotations

import hashlib
import hmac
import json
import sys
import unittest
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from app.config import GITHUB_WEBHOOK_SECRET
from app.main import app


class SentinelBackendTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(app)
        cls.client.__enter__()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.__exit__(None, None, None)

    def test_health_and_prometheus_metrics(self) -> None:
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["status"], "ok")

        m = self.client.get("/metrics")
        self.assertEqual(m.status_code, 200)
        self.assertIn("sentinel_requests_total", m.text)

    def test_seeded_prs_and_detail(self) -> None:
        r = self.client.get("/api/prs")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertGreaterEqual(data["total"], 5)
        first_id = data["items"][0]["id"]

        d = self.client.get(f"/api/prs/{first_id}")
        self.assertEqual(d.status_code, 200)
        self.assertIn("top_drivers", d.json())
        self.assertIn("generated_tests", d.json())

    def test_analyze_with_real_ast_mutation_testing(self) -> None:
        source_code = (
            "def apply_discount(price: float, rate: float) -> float:\n"
            "    if price < 0:\n"
            "        raise ValueError('negative price')\n"
            "    if rate < 0 or rate > 1:\n"
            "        raise ValueError('invalid rate')\n"
            "    return round(price * (1.0 - rate), 2)\n"
        )
        diff = (
            "--- a/billing/discount.py\n"
            "+++ b/billing/discount.py\n"
            "@@ -1,0 +1,8 @@\n"
            "+def apply_discount(price: float, rate: float) -> float:\n"
            "+    if price < 0:\n"
            "+        raise ValueError('negative price')\n"
            "+    if rate < 0 or rate > 1:\n"
            "+        raise ValueError('invalid rate')\n"
            "+    return round(price * (1.0 - rate), 2)\n"
        )
        r = self.client.post(
            "/api/analyze",
            json={
                "repo_name": "PranavRoy07/sentinel-demo",
                "pr_number": 888,
                "title": "Test AST mutation verification",
                "author": "PranavRoy07",
                "branch": "test/ast-mut",
                "diff_text": diff,
                "source_code": source_code,
                "persist": False,
            },
        )
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertGreater(len(body["top_drivers"]), 0)
        self.assertEqual(len(body["generated_tests"]), 1)
        gt = body["generated_tests"][0]
        self.assertTrue(gt["passed"])
        self.assertGreaterEqual(gt["mutants_total"], 3)
        self.assertGreaterEqual(gt["mutation_score"], 60.0)

    def test_webhook_hmac_and_idempotency(self) -> None:
        payload = json.dumps({
            "repository": {"full_name": "PranavRoy07/sentinel-demo"},
            "pull_request": {
                "number": 905,
                "title": "Webhook test PR",
                "user": {"login": "PranavRoy07"},
                "head": {"ref": "feat/webhook-test"},
                "diff": "+++ b/app/auth.py\n+def check(x):\n+    return x > 0\n",
            },
        }).encode("utf-8")

        # Invalid signature rejected
        bad = self.client.post(
            "/webhooks/github",
            content=payload,
            headers={"X-Hub-Signature-256": "sha256=invalid", "X-GitHub-Delivery": "deliv-invalid"},
        )
        self.assertEqual(bad.status_code, 401)

        sig = "sha256=" + hmac.new(GITHUB_WEBHOOK_SECRET.encode("utf-8"), payload, hashlib.sha256).hexdigest()
        headers = {"X-Hub-Signature-256": sig, "X-GitHub-Delivery": f"deliv-replay-{uuid.uuid4().hex[:8]}"}

        first = self.client.post("/webhooks/github", content=payload, headers=headers)
        self.assertEqual(first.status_code, 200)
        self.assertFalse(first.json()["duplicate"])

        # Replay with same delivery ID must be deduplicated
        second = self.client.post("/webhooks/github", content=payload, headers=headers)
        self.assertEqual(second.status_code, 200)
        self.assertTrue(second.json()["duplicate"])

    def test_analytics_overview(self) -> None:
        r = self.client.get("/api/analytics/overview")
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertIn("kpis", body)
        self.assertIn("repos", body)
        self.assertIn("hotspots", body)


if __name__ == "__main__":
    unittest.main()
