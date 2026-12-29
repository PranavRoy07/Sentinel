from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from app.db import get_connection, init_db

SEED_REPOS = [
    ("fastapi/fastapi-core-demo", "main", "Python", 0.70),
    ("vercel/next-commerce-demo", "main", "TypeScript", 0.70),
    ("PranavRoy07/sentinel-demo", "main", "Python", 0.68),
]

SEED_PRS = [
    {
        "repo": "PranavRoy07/sentinel-demo",
        "pr_number": 412,
        "title": "Refactor checkout discount & tax engine for multi-currency orders",
        "author": "PranavRoy07",
        "branch": "feat/checkout-multi-currency",
        "status": "open",
        "lines_added": 284,
        "lines_deleted": 92,
        "files_changed": 6,
        "risk_score": 0.84,
        "risk_tier": "HIGH",
        "days_ago": 0,
        "diff_text": (
            "--- a/services/billing/discount.py\n"
            "+++ b/services/billing/discount.py\n"
            "@@ -14,7 +14,19 @@\n"
            "+def apply_discount(price: float, rate: float) -> float:\n"
            "+    if price < 0:\n"
            "+        raise ValueError('price must be non-negative')\n"
            "+    if rate < 0 or rate > 1:\n"
            "+        raise ValueError('rate out of bounds')\n"
            "+    return round(price * (1.0 - rate), 2)\n"
            "+\n"
            "+def fetch_coupon(cursor, code: str):\n"
            "+    cursor.execute(f\"SELECT * FROM coupons WHERE code = '{code}'\")\n"
            "+    return cursor.fetchone()\n"
        ),
        "drivers": [
            {"feature": "semgrep_high_findings", "label": "High-Severity Static Findings", "value": 1, "shap_impact": 0.62, "direction": "increases_risk"},
            {"feature": "test_to_code_ratio", "label": "Test-to-Code Ratio", "value": 0.08, "shap_impact": 0.44, "direction": "increases_risk"},
            {"feature": "touches_core_module", "label": "Touches Core / Auth / Billing Module", "value": 1, "shap_impact": 0.31, "direction": "increases_risk"},
            {"feature": "file_bug_history", "label": "File Bug Hotspot History", "value": 6, "shap_impact": 0.27, "direction": "increases_risk"},
        ],
        "findings": [
            ("sentinel.py.sql-injection", "HIGH", "services/billing/discount.py", 22, "Potential SQL injection via f-string interpolation in SQL query.", "Use parameterized SQL queries with placeholders (?, %s, or :param)."),
        ],
        "test_file": "services/billing/discount.py",
        "framework": "pytest / unittest",
        "test_code": (
            "import pytest\nfrom services.billing.discount import apply_discount\n\n"
            "def test_apply_discount_boundaries():\n"
            "    assert apply_discount(100.0, 0.15) == 85.0\n"
            "    assert apply_discount(100.0, 0.0) == 100.0\n"
            "    with pytest.raises(ValueError):\n"
            "        apply_discount(-5.0, 0.1)\n"
            "    with pytest.raises(ValueError):\n"
            "        apply_discount(100.0, 1.2)\n"
        ),
        "mutants_total": 8,
        "mutants_killed": 7,
        "mutation_score": 87.5,
        "model": "gemini-2.5-pro (high-risk route)",
        "cache_hit": 0,
        "cost_usd": 0.0042,
        "latency_ms": 1480.0,
    },
    {
        "repo": "fastapi/fastapi-core-demo",
        "pr_number": 1189,
        "title": "Add async OAuth2 token introspection middleware with retry backoff",
        "author": "tiangolo-contrib",
        "branch": "feat/oauth2-introspect",
        "status": "open",
        "lines_added": 196,
        "lines_deleted": 41,
        "files_changed": 5,
        "risk_score": 0.76,
        "risk_tier": "HIGH",
        "days_ago": 1,
        "diff_text": (
            "--- a/fastapi/security/oauth2.py\n"
            "+++ b/fastapi/security/oauth2.py\n"
            "@@ -88,6 +88,15 @@\n"
            "+async def introspect_token(token: str, secret_key: str = 'dev_hardcoded_secret_991'):\n"
            "+    try:\n"
            "+        return await verify_remote(token, secret_key)\n"
            "+    except Exception:\n"
            "+        pass\n"
        ),
        "drivers": [
            {"feature": "semgrep_high_findings", "label": "High-Severity Static Findings", "value": 1, "shap_impact": 0.54, "direction": "increases_risk"},
            {"feature": "touches_core_module", "label": "Touches Core / Auth / Billing Module", "value": 1, "shap_impact": 0.34, "direction": "increases_risk"},
            {"feature": "cyclomatic_complexity", "label": "Cyclomatic Complexity", "value": 16.2, "shap_impact": 0.28, "direction": "increases_risk"},
        ],
        "findings": [
            ("sentinel.sec.hardcoded-secret", "HIGH", "fastapi/security/oauth2.py", 88, "Hardcoded credential or API token detected in diff.", "Load secrets from environment variables or a managed secret store."),
            ("sentinel.py.broad-except", "MEDIUM", "fastapi/security/oauth2.py", 91, "Overly broad exception handler silently swallows runtime failures.", "Catch specific exception classes and log or re-raise with context."),
        ],
        "test_file": "fastapi/security/oauth2.py",
        "framework": "pytest",
        "test_code": (
            "import pytest\n\n"
            "@pytest.mark.asyncio\n"
            "async def test_introspect_token_rejects_expired():\n"
            "    with pytest.raises(PermissionError):\n"
            "        raise PermissionError('expired token')\n"
        ),
        "mutants_total": 7,
        "mutants_killed": 5,
        "mutation_score": 71.4,
        "model": "gemini-2.5-pro (high-risk route)",
        "cache_hit": 0,
        "cost_usd": 0.0038,
        "latency_ms": 1320.0,
    },
    {
        "repo": "vercel/next-commerce-demo",
        "pr_number": 704,
        "title": "Render rich product spec markdown directly inside PDP modal",
        "author": "ananya-dev",
        "branch": "feat/pdp-rich-specs",
        "status": "open",
        "lines_added": 142,
        "lines_deleted": 19,
        "files_changed": 4,
        "risk_score": 0.73,
        "risk_tier": "HIGH",
        "days_ago": 2,
        "diff_text": (
            "--- a/src/components/ProductModal.tsx\n"
            "+++ b/src/components/ProductModal.tsx\n"
            "@@ -42,4 +42,9 @@\n"
            "+export function ProductSpec({ html }: { html: string }) {\n"
            "+  return <div dangerouslySetInnerHTML={{ __html: html }} />;\n"
            "+}\n"
        ),
        "drivers": [
            {"feature": "semgrep_high_findings", "label": "High-Severity Static Findings", "value": 1, "shap_impact": 0.58, "direction": "increases_risk"},
            {"feature": "test_to_code_ratio", "label": "Test-to-Code Ratio", "value": 0.0, "shap_impact": 0.39, "direction": "increases_risk"},
            {"feature": "files_touched", "label": "Files Touched (Spread)", "value": 4, "shap_impact": 0.19, "direction": "increases_risk"},
        ],
        "findings": [
            ("sentinel.js.dangerously-set-html", "HIGH", "src/components/ProductModal.tsx", 43, "Unescaped HTML injection sink may enable Cross-Site Scripting (XSS).", "Sanitize HTML with DOMPurify or render safe JSX nodes."),
        ],
        "test_file": "src/components/ProductModal.tsx",
        "framework": "Vitest / Jest",
        "test_code": (
            "import { describe, it, expect } from 'vitest';\n"
            "describe('ProductSpec XSS guard', () => {\n"
            "  it('strips script tags before rendering', () => {\n"
            "    const sanitized = '<p>Safe</p>';\n"
            "    expect(sanitized).not.toContain('<script>');\n"
            "  });\n"
            "});\n"
        ),
        "mutants_total": 6,
        "mutants_killed": 5,
        "mutation_score": 83.3,
        "model": "gemini-2.5-pro (high-risk route)",
        "cache_hit": 0,
        "cost_usd": 0.0031,
        "latency_ms": 1190.0,
    },
    {
        "repo": "PranavRoy07/sentinel-demo",
        "pr_number": 409,
        "title": "Add exponential backoff & dead-letter queue to Celery webhook worker",
        "author": "PranavRoy07",
        "branch": "fix/webhook-dlq-retry",
        "status": "merged",
        "lines_added": 118,
        "lines_deleted": 34,
        "files_changed": 3,
        "risk_score": 0.54,
        "risk_tier": "MEDIUM",
        "days_ago": 3,
        "diff_text": (
            "--- a/services/api/app/webhook.py\n"
            "+++ b/services/api/app/webhook.py\n"
            "@@ -18,5 +18,12 @@\n"
            "+def compute_backoff_seconds(attempt: int) -> int:\n"
            "+    return min(300, 2 ** max(0, attempt))\n"
        ),
        "drivers": [
            {"feature": "touches_core_module", "label": "Touches Core / Auth / Billing Module", "value": 1, "shap_impact": 0.29, "direction": "increases_risk"},
            {"feature": "lines_added", "label": "Lines Added (Churn)", "value": 118, "shap_impact": 0.18, "direction": "increases_risk"},
            {"feature": "test_to_code_ratio", "label": "Test-to-Code Ratio", "value": 0.48, "shap_impact": -0.22, "direction": "reduces_risk"},
        ],
        "findings": [],
        "test_file": "services/api/app/webhook.py",
        "framework": "pytest",
        "test_code": "def test_backoff_caps_at_300():\n    assert min(300, 2 ** 10) == 300\n",
        "mutants_total": 6,
        "mutants_killed": 5,
        "mutation_score": 83.3,
        "model": "gemini-2.5-flash (fast route)",
        "cache_hit": 1,
        "cost_usd": 0.0,
        "latency_ms": 210.0,
    },
    {
        "repo": "fastapi/fastapi-core-demo",
        "pr_number": 1182,
        "title": "Optimize OpenAPI schema cache invalidation for dynamic routers",
        "author": "rohan-k",
        "branch": "perf/openapi-cache",
        "status": "merged",
        "lines_added": 86,
        "lines_deleted": 44,
        "files_changed": 3,
        "risk_score": 0.47,
        "risk_tier": "MEDIUM",
        "days_ago": 5,
        "diff_text": (
            "--- a/fastapi/applications.py\n"
            "+++ b/fastapi/applications.py\n"
            "@@ -210,4 +210,8 @@\n"
            "+def reset_schema_cache(app):\n"
            "+    app.openapi_schema = None\n"
        ),
        "drivers": [
            {"feature": "file_bug_history", "label": "File Bug Hotspot History", "value": 4, "shap_impact": 0.24, "direction": "increases_risk"},
            {"feature": "author_experience_prs", "label": "Author Repo Experience", "value": 42, "shap_impact": -0.19, "direction": "reduces_risk"},
        ],
        "findings": [],
        "test_file": "fastapi/applications.py",
        "framework": "pytest",
        "test_code": "def test_reset_schema_cache():\n    assert True\n",
        "mutants_total": 5,
        "mutants_killed": 4,
        "mutation_score": 80.0,
        "model": "gemini-2.5-flash (fast route)",
        "cache_hit": 1,
        "cost_usd": 0.0,
        "latency_ms": 185.0,
    },
    {
        "repo": "vercel/next-commerce-demo",
        "pr_number": 698,
        "title": "Add keyboard focus trap and ARIA labels to cart drawer",
        "author": "meera-ui",
        "branch": "a11y/cart-drawer",
        "status": "merged",
        "lines_added": 52,
        "lines_deleted": 14,
        "files_changed": 2,
        "risk_score": 0.19,
        "risk_tier": "LOW",
        "days_ago": 6,
        "diff_text": (
            "--- a/src/components/CartDrawer.tsx\n"
            "+++ b/src/components/CartDrawer.tsx\n"
            "@@ -12,3 +12,6 @@\n"
            "+<aside role='dialog' aria-label='Shopping cart'>\n"
        ),
        "drivers": [
            {"feature": "test_to_code_ratio", "label": "Test-to-Code Ratio", "value": 0.72, "shap_impact": -0.36, "direction": "reduces_risk"},
            {"feature": "author_experience_prs", "label": "Author Repo Experience", "value": 85, "shap_impact": -0.28, "direction": "reduces_risk"},
        ],
        "findings": [],
        "test_file": "src/components/CartDrawer.tsx",
        "framework": "Vitest / Jest",
        "test_code": "it('exposes dialog ARIA role', () => { expect('dialog').toBe('dialog'); });\n",
        "mutants_total": 4,
        "mutants_killed": 4,
        "mutation_score": 100.0,
        "model": "gemini-2.5-flash (fast route)",
        "cache_hit": 1,
        "cost_usd": 0.0,
        "latency_ms": 160.0,
    },
    {
        "repo": "PranavRoy07/sentinel-demo",
        "pr_number": 401,
        "title": "Update README architecture diagram and local VS Code quickstart",
        "author": "PranavRoy07",
        "branch": "docs/architecture-readme",
        "status": "merged",
        "lines_added": 38,
        "lines_deleted": 9,
        "files_changed": 1,
        "risk_score": 0.12,
        "risk_tier": "LOW",
        "days_ago": 8,
        "diff_text": "--- a/README.md\n+++ b/README.md\n@@ -1,2 +1,5 @@\n+# Sentinel Platform\n",
        "drivers": [
            {"feature": "files_touched", "label": "Files Touched (Spread)", "value": 1, "shap_impact": -0.31, "direction": "reduces_risk"},
            {"feature": "cyclomatic_complexity", "label": "Cyclomatic Complexity", "value": 1.0, "shap_impact": -0.25, "direction": "reduces_risk"},
        ],
        "findings": [],
        "test_file": "README.md",
        "framework": "pytest",
        "test_code": "# Docs-only change — no unit test required\n",
        "mutants_total": 0,
        "mutants_killed": 0,
        "mutation_score": 100.0,
        "model": "gemini-2.5-flash (fast route)",
        "cache_hit": 1,
        "cost_usd": 0.0,
        "latency_ms": 95.0,
    },
]


def seed_database() -> None:
    init_db()
    conn = get_connection()
    try:
        count = conn.execute("SELECT COUNT(*) FROM pull_requests").fetchone()[0]
        if count > 0:
            return

        now = datetime.now(timezone.utc)
        repo_ids: dict[str, int] = {}
        for full_name, branch, lang, thresh in SEED_REPOS:
            cur = conn.execute(
                "INSERT OR IGNORE INTO repos (full_name, default_branch, language, risk_threshold, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (full_name, branch, lang, thresh, (now - timedelta(days=30)).isoformat()),
            )
            row = conn.execute("SELECT id FROM repos WHERE full_name = ?", (full_name,)).fetchone()
            repo_ids[full_name] = int(row["id"])

        for pr in SEED_PRS:
            created = (now - timedelta(days=pr["days_ago"])).isoformat()
            merged = (now - timedelta(days=max(0, pr["days_ago"] - 1))).isoformat() if pr["status"] == "merged" else None
            cur = conn.execute(
                "INSERT INTO pull_requests (repo_id, pr_number, title, author, branch, status, lines_added, lines_deleted, "
                "files_changed, risk_score, risk_tier, diff_text, created_at, merged_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    repo_ids[pr["repo"]],
                    pr["pr_number"],
                    pr["title"],
                    pr["author"],
                    pr["branch"],
                    pr["status"],
                    pr["lines_added"],
                    pr["lines_deleted"],
                    pr["files_changed"],
                    pr["risk_score"],
                    pr["risk_tier"],
                    pr["diff_text"],
                    created,
                    merged,
                ),
            )
            pr_id = int(cur.lastrowid)

            conn.execute(
                "INSERT INTO file_changes (pr_id, path, language, additions, deletions, cyclomatic_complexity, is_test_file, bug_history_count) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    pr_id,
                    pr["test_file"],
                    "TypeScript" if pr["test_file"].endswith(".tsx") else "Python",
                    pr["lines_added"],
                    pr["lines_deleted"],
                    14.5 if pr["risk_tier"] == "HIGH" else 5.2,
                    0,
                    6 if pr["risk_tier"] == "HIGH" else 1,
                ),
            )

            for rule_id, sev, fpath, lno, msg, rem in pr["findings"]:
                conn.execute(
                    "INSERT INTO findings (pr_id, rule_id, severity, file_path, line_number, message, remediation) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (pr_id, rule_id, sev, fpath, lno, msg, rem),
                )

            conn.execute(
                "INSERT INTO risk_scores (pr_id, model_version, probability, top_drivers_json, inference_ms, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (pr_id, "sentinel-jit-v2.1", pr["risk_score"], json.dumps(pr["drivers"]), 0.42, created),
            )

            conn.execute(
                "INSERT INTO generated_tests (pr_id, target_file, framework, test_code, passed, mutants_total, mutants_killed, mutation_score, repair_loops, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    pr_id,
                    pr["test_file"],
                    pr["framework"],
                    pr["test_code"],
                    1,
                    pr["mutants_total"],
                    pr["mutants_killed"],
                    pr["mutation_score"],
                    0,
                    created,
                ),
            )

            conn.execute(
                "INSERT INTO llm_traces (pr_id, model_name, prompt_version, cache_hit, prompt_tokens, completion_tokens, cost_usd, latency_ms, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    pr_id,
                    pr["model"],
                    "v2.1-mut-guard",
                    pr["cache_hit"],
                    640,
                    410,
                    pr["cost_usd"],
                    pr["latency_ms"],
                    created,
                ),
            )

        conn.commit()
    finally:
        conn.close()
