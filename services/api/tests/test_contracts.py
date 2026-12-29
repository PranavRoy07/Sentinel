from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app


class OpenAPIContractTests(unittest.TestCase):
    def test_openapi_schema_exposes_core_routes(self) -> None:
        schema = app.openapi()
        paths = schema.get("paths", {})
        for expected in ["/health", "/metrics", "/api/prs", "/api/analyze", "/webhooks/github", "/api/analytics/overview"]:
            self.assertIn(expected, paths)


if __name__ == "__main__":
    unittest.main()
