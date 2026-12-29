"""Executes Sentinel's dbt-style SQL analytics marts & data quality assertions."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "services" / "api"))

from app.db import get_connection
from app.seed import seed_database


def run_marts() -> dict:
    seed_database()
    conn = get_connection()
    try:
        marts = {}
        rows = conn.execute(
            "SELECT r.full_name, COUNT(p.id) AS total_prs, "
            "ROUND(AVG(p.risk_score), 3) AS avg_risk, "
            "ROUND(AVG(gt.mutation_score), 1) AS avg_mutation_score, "
            "SUM(CASE WHEN p.risk_tier='HIGH' THEN 1 ELSE 0 END) AS high_risk_count "
            "FROM repos r LEFT JOIN pull_requests p ON p.repo_id = r.id "
            "LEFT JOIN generated_tests gt ON gt.pr_id = p.id GROUP BY r.id"
        ).fetchall()
        marts["dim_repos"] = [dict(r) for r in rows]

        # Data quality assertions (mirrors dbt schema.yml tests)
        invalid_tiers = conn.execute(
            "SELECT COUNT(*) FROM pull_requests WHERE risk_tier NOT IN ('LOW', 'MEDIUM', 'HIGH')"
        ).fetchone()[0]
        assert invalid_tiers == 0, f"Found {invalid_tiers} invalid risk tiers"

        null_ids = conn.execute("SELECT COUNT(*) FROM pull_requests WHERE id IS NULL").fetchone()[0]
        assert null_ids == 0, "Null primary keys found"

        marts["dbt_tests_passed"] = True
        print(json.dumps(marts, indent=2))
        return marts
    finally:
        conn.close()


if __name__ == "__main__":
    run_marts()
