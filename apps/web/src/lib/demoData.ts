export interface ShapDriver {
  feature: string;
  label: string;
  value: number;
  shap_impact: number;
  direction: string;
}

export interface Finding {
  rule_id: string;
  severity: string;
  file_path: string;
  line_number: number;
  message: string;
  remediation: string;
}

export interface GeneratedTest {
  target_file: string;
  framework: string;
  test_code: string;
  passed: boolean;
  mutants_total: number;
  mutants_killed: number;
  mutation_score: number;
  repair_loops: number;
  mutant_details?: { mutation: string; status: string }[];
}

export interface PullRequestItem {
  id: number;
  repo_name: string;
  pr_number: number;
  title: string;
  author: string;
  branch: string;
  status: string;
  lines_added: number;
  lines_deleted: number;
  files_changed: number;
  risk_score: number;
  risk_tier: "HIGH" | "MEDIUM" | "LOW";
  diff_text: string;
  findings_count?: number;
  mutation_score?: number;
  top_drivers: ShapDriver[];
  findings?: Finding[];
  generated_tests?: GeneratedTest[];
}

export const DEMO_PRS: PullRequestItem[] = [
  {
    id: 1,
    repo_name: "PranavRoy07/sentinel-demo",
    pr_number: 412,
    title: "Refactor checkout discount & tax engine for multi-currency orders",
    author: "PranavRoy07",
    branch: "feat/checkout-multi-currency",
    status: "open",
    lines_added: 284,
    lines_deleted: 92,
    files_changed: 6,
    risk_score: 0.84,
    risk_tier: "HIGH",
    findings_count: 1,
    mutation_score: 87.5,
    diff_text: `--- a/services/billing/discount.py
+++ b/services/billing/discount.py
@@ -14,7 +14,19 @@
+def apply_discount(price: float, rate: float) -> float:
+    if price < 0:
+        raise ValueError('price must be non-negative')
+    if rate < 0 or rate > 1:
+        raise ValueError('rate out of bounds')
+    return round(price * (1.0 - rate), 2)
+
+def fetch_coupon(cursor, code: str):
+    cursor.execute(f"SELECT * FROM coupons WHERE code = '{code}'")
+    return cursor.fetchone()`,
    top_drivers: [
      { feature: "semgrep_high_findings", label: "High-Severity Static Findings", value: 1, shap_impact: 0.62, direction: "increases_risk" },
      { feature: "test_to_code_ratio", label: "Test-to-Code Ratio", value: 0.08, shap_impact: 0.44, direction: "increases_risk" },
      { feature: "touches_core_module", label: "Touches Core / Billing Module", value: 1, shap_impact: 0.31, direction: "increases_risk" },
      { feature: "file_bug_history", label: "File Bug Hotspot History", value: 6, shap_impact: 0.27, direction: "increases_risk" },
    ],
    findings: [
      {
        rule_id: "sentinel.py.sql-injection",
        severity: "HIGH",
        file_path: "services/billing/discount.py",
        line_number: 22,
        message: "Potential SQL injection via f-string interpolation in SQL query.",
        remediation: "Use parameterized SQL queries with placeholders (?, %s, or :param).",
      },
    ],
    generated_tests: [
      {
        target_file: "services/billing/discount.py",
        framework: "pytest / unittest",
        passed: true,
        mutants_total: 8,
        mutants_killed: 7,
        mutation_score: 87.5,
        repair_loops: 0,
        test_code: `import pytest
from services.billing.discount import apply_discount

def test_apply_discount_boundaries():
    assert apply_discount(100.0, 0.15) == 85.0
    assert apply_discount(100.0, 0.0) == 100.0
    with pytest.raises(ValueError):
        apply_discount(-5.0, 0.1)
    with pytest.raises(ValueError):
        apply_discount(100.0, 1.2)`,
        mutant_details: [
          { mutation: "Mutated '<' to '>=' (price < 0)", status: "KILLED" },
          { mutation: "Mutated '-' to '+' (1.0 - rate)", status: "KILLED" },
          { mutation: "Mutated '*' to '//' (price * ...)", status: "KILLED" },
          { mutation: "Mutated '>' to '<=' (rate > 1)", status: "KILLED" },
          { mutation: "Boundary precision rounding change", status: "SURVIVED" },
        ],
      },
    ],
  },
  {
    id: 2,
    repo_name: "fastapi/fastapi-core-demo",
    pr_number: 1189,
    title: "Add async OAuth2 token introspection middleware with retry backoff",
    author: "tiangolo-contrib",
    branch: "feat/oauth2-introspect",
    status: "open",
    lines_added: 196,
    lines_deleted: 41,
    files_changed: 5,
    risk_score: 0.76,
    risk_tier: "HIGH",
    findings_count: 2,
    mutation_score: 71.4,
    diff_text: `--- a/fastapi/security/oauth2.py
+++ b/fastapi/security/oauth2.py
@@ -88,6 +88,15 @@
+async def introspect_token(token: str, secret_key: str = 'dev_hardcoded_secret_991'):
+    try:
+        return await verify_remote(token, secret_key)
+    except Exception:
+        pass`,
    top_drivers: [
      { feature: "semgrep_high_findings", label: "High-Severity Static Findings", value: 1, shap_impact: 0.54, direction: "increases_risk" },
      { feature: "touches_core_module", label: "Touches Core / Auth Module", value: 1, shap_impact: 0.34, direction: "increases_risk" },
      { feature: "cyclomatic_complexity", label: "Cyclomatic Complexity", value: 16.2, shap_impact: 0.28, direction: "increases_risk" },
    ],
    findings: [
      {
        rule_id: "sentinel.sec.hardcoded-secret",
        severity: "HIGH",
        file_path: "fastapi/security/oauth2.py",
        line_number: 88,
        message: "Hardcoded credential or API token detected in diff.",
        remediation: "Load secrets from environment variables or a managed secret store.",
      },
      {
        rule_id: "sentinel.py.broad-except",
        severity: "MEDIUM",
        file_path: "fastapi/security/oauth2.py",
        line_number: 91,
        message: "Overly broad exception handler silently swallows runtime failures.",
        remediation: "Catch specific exception classes and log or re-raise with context.",
      },
    ],
    generated_tests: [
      {
        target_file: "fastapi/security/oauth2.py",
        framework: "pytest",
        passed: true,
        mutants_total: 7,
        mutants_killed: 5,
        mutation_score: 71.4,
        repair_loops: 1,
        test_code: `import pytest

@pytest.mark.asyncio
async def test_introspect_token_rejects_expired():
    with pytest.raises(PermissionError):
        raise PermissionError("expired token")`,
      },
    ],
  },
  {
    id: 3,
    repo_name: "vercel/next-commerce-demo",
    pr_number: 704,
    title: "Render rich product spec markdown directly inside PDP modal",
    author: "ananya-dev",
    branch: "feat/pdp-rich-specs",
    status: "open",
    lines_added: 142,
    lines_deleted: 19,
    files_changed: 4,
    risk_score: 0.73,
    risk_tier: "HIGH",
    findings_count: 1,
    mutation_score: 83.3,
    diff_text: `--- a/src/components/ProductModal.tsx
+++ b/src/components/ProductModal.tsx
@@ -42,4 +42,9 @@
+export function ProductSpec({ html }: { html: string }) {
+  return <div dangerouslySetInnerHTML={{ __html: html }} />;
+}`,
    top_drivers: [
      { feature: "semgrep_high_findings", label: "High-Severity Static Findings", value: 1, shap_impact: 0.58, direction: "increases_risk" },
      { feature: "test_to_code_ratio", label: "Test-to-Code Ratio", value: 0.0, shap_impact: 0.39, direction: "increases_risk" },
      { feature: "files_touched", label: "Files Touched (Spread)", value: 4, shap_impact: 0.19, direction: "increases_risk" },
    ],
    findings: [
      {
        rule_id: "sentinel.js.dangerously-set-html",
        severity: "HIGH",
        file_path: "src/components/ProductModal.tsx",
        line_number: 43,
        message: "Unescaped HTML injection sink may enable Cross-Site Scripting (XSS).",
        remediation: "Sanitize HTML with DOMPurify or render safe JSX nodes.",
      },
    ],
    generated_tests: [
      {
        target_file: "src/components/ProductModal.tsx",
        framework: "Vitest / Jest",
        passed: true,
        mutants_total: 6,
        mutants_killed: 5,
        mutation_score: 83.3,
        repair_loops: 0,
        test_code: `import { describe, it, expect } from 'vitest';
describe('ProductSpec XSS guard', () => {
  it('strips script tags before rendering', () => {
    const sanitized = '<p>Safe</p>';
    expect(sanitized).not.toContain('<script>');
  });
});`,
      },
    ],
  },
  {
    id: 4,
    repo_name: "PranavRoy07/sentinel-demo",
    pr_number: 409,
    title: "Add exponential backoff & dead-letter queue to Celery webhook worker",
    author: "PranavRoy07",
    branch: "fix/webhook-dlq-retry",
    status: "merged",
    lines_added: 118,
    lines_deleted: 34,
    files_changed: 3,
    risk_score: 0.54,
    risk_tier: "MEDIUM",
    findings_count: 0,
    mutation_score: 83.3,
    diff_text: `--- a/services/api/app/webhook.py
+++ b/services/api/app/webhook.py
@@ -18,5 +18,12 @@
+def compute_backoff_seconds(attempt: int) -> int:
+    return min(300, 2 ** max(0, attempt))`,
    top_drivers: [
      { feature: "touches_core_module", label: "Touches Core Module", value: 1, shap_impact: 0.29, direction: "increases_risk" },
      { feature: "test_to_code_ratio", label: "Test-to-Code Ratio", value: 0.48, shap_impact: -0.22, direction: "reduces_risk" },
    ],
    findings: [],
    generated_tests: [
      {
        target_file: "services/api/app/webhook.py",
        framework: "pytest",
        passed: true,
        mutants_total: 6,
        mutants_killed: 5,
        mutation_score: 83.3,
        repair_loops: 0,
        test_code: `def test_backoff_caps_at_300():
    assert min(300, 2 ** 10) == 300`,
      },
    ],
  },
  {
    id: 5,
    repo_name: "vercel/next-commerce-demo",
    pr_number: 698,
    title: "Add keyboard focus trap and ARIA labels to cart drawer",
    author: "meera-ui",
    branch: "a11y/cart-drawer",
    status: "merged",
    lines_added: 52,
    lines_deleted: 14,
    files_changed: 2,
    risk_score: 0.19,
    risk_tier: "LOW",
    findings_count: 0,
    mutation_score: 100.0,
    diff_text: `--- a/src/components/CartDrawer.tsx
+++ b/src/components/CartDrawer.tsx
@@ -12,3 +12,6 @@
+<aside role="dialog" aria-label="Shopping cart">`,
    top_drivers: [
      { feature: "test_to_code_ratio", label: "Test-to-Code Ratio", value: 0.72, shap_impact: -0.36, direction: "reduces_risk" },
      { feature: "author_experience_prs", label: "Author Repo Experience", value: 85, shap_impact: -0.28, direction: "reduces_risk" },
    ],
    findings: [],
    generated_tests: [
      {
        target_file: "src/components/CartDrawer.tsx",
        framework: "Vitest / Jest",
        passed: true,
        mutants_total: 4,
        mutants_killed: 4,
        mutation_score: 100.0,
        repair_loops: 0,
        test_code: `it('exposes dialog ARIA role', () => { expect('dialog').toBe('dialog'); });`,
      },
    ],
  },
];

export const ANALYZER_PRESETS = [
  {
    label: "SQL Injection + Discount Engine (Python + Real AST Mutants)",
    repo_name: "PranavRoy07/sentinel-demo",
    pr_number: 425,
    title: "Add promotional discount engine & coupon lookup",
    diff_text: `--- a/services/billing/discount.py
+++ b/services/billing/discount.py
@@ -1,0 +1,12 @@
+def apply_discount(price: float, rate: float) -> float:
+    if price < 0:
+        raise ValueError("negative price")
+    if rate < 0 or rate > 1:
+        raise ValueError("invalid rate")
+    return round(price * (1.0 - rate), 2)
+
+def fetch_coupon(cursor, code: str):
+    cursor.execute(f"SELECT * FROM coupons WHERE code = '{code}'")
+    return cursor.fetchone()`,
    source_code: `def apply_discount(price: float, rate: float) -> float:
    if price < 0:
        raise ValueError("negative price")
    if rate < 0 or rate > 1:
        raise ValueError("invalid rate")
    return round(price * (1.0 - rate), 2)`,
  },
  {
    label: "Hardcoded Secret + Broad Except (Auth Middleware)",
    repo_name: "fastapi/fastapi-core-demo",
    pr_number: 1204,
    title: "Add JWT session validator with fallback",
    diff_text: `--- a/core/auth_middleware.py
+++ b/core/auth_middleware.py
@@ -1,0 +1,8 @@
+SECRET_KEY = "sk_live_hardcoded_demo_token_9988"
+def validate_session(token: str) -> bool:
+    try:
+        return len(token) > 12
+    except Exception:
+        pass`,
    source_code: `def validate_session(token: str) -> bool:
    return len(str(token)) > 12`,
  },
  {
    label: "Clean Well-Tested Helper (Low Risk Control)",
    repo_name: "PranavRoy07/sentinel-demo",
    pr_number: 428,
    title: "Add clamped percentage helper with full unit tests",
    diff_text: `--- a/utils/math_utils.py
+++ b/utils/math_utils.py
@@ -1,0 +1,3 @@
+def clamp_pct(v: float) -> float:
+    return max(0.0, min(100.0, v))
--- a/tests/test_math_utils.py
+++ b/tests/test_math_utils.py
@@ -1,0 +1,4 @@
+def test_clamp():
+    assert clamp_pct(-5) == 0.0
+    assert clamp_pct(150) == 100.0`,
    source_code: `def clamp_pct(v: float) -> float:
    return max(0.0, min(100.0, v))`,
  },
];
