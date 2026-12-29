from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "sentinel.db"
MODEL_ARTIFACT_PATH = PROJECT_ROOT / "ml" / "artifacts" / "risk_model.json"
METRICS_ARTIFACT_PATH = PROJECT_ROOT / "ml" / "artifacts" / "metrics.json"
EVALS_RESULT_PATH = PROJECT_ROOT / "evals" / "results.json"

SENTINEL_ENV = os.getenv("SENTINEL_ENV", "local")
DB_PATH = Path(os.getenv("SENTINEL_DB_PATH", str(DEFAULT_DB_PATH)))
GITHUB_WEBHOOK_SECRET = os.getenv("GITHUB_WEBHOOK_SECRET", "sentinel_dev_secret")
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8000",
    "*",
]
