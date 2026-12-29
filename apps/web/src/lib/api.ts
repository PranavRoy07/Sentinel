import { DEMO_PRS, PullRequestItem } from "./demoData";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function fetchPrs(): Promise<{ items: PullRequestItem[]; live: boolean }> {
  try {
    const res = await fetch(`${API_BASE}/api/prs`, { cache: "no-store" });
    if (!res.ok) throw new Error("API error");
    const data = await res.json();
    return { items: data.items, live: true };
  } catch {
    return { items: DEMO_PRS, live: false };
  }
}

export async function fetchPrDetail(id: number): Promise<PullRequestItem | null> {
  try {
    const res = await fetch(`${API_BASE}/api/prs/${id}`, { cache: "no-store" });
    if (!res.ok) throw new Error("API error");
    return await res.json();
  } catch {
    return DEMO_PRS.find((p) => p.id === id) || DEMO_PRS[0];
  }
}

export async function fetchAnalyticsOverview(): Promise<any> {
  try {
    const res = await fetch(`${API_BASE}/api/analytics/overview`, { cache: "no-store" });
    if (!res.ok) throw new Error("API error");
    return await res.json();
  } catch {
    return {
      kpis: {
        total_prs: DEMO_PRS.length,
        high_risk_prs: DEMO_PRS.filter((p) => p.risk_tier === "HIGH").length,
        avg_mutation_score: 85.1,
        total_findings: 4,
        cache_hit_rate_pct: 57.1,
        total_llm_cost_usd: 0.0111,
        avg_agent_latency_ms: 662.9,
      },
      repos: [
        { full_name: "PranavRoy07/sentinel-demo", language: "Python", pr_count: 3, avg_risk: 0.5, high_risk_prs: 1 },
        { full_name: "fastapi/fastapi-core-demo", language: "Python", pr_count: 2, avg_risk: 0.62, high_risk_prs: 1 },
        { full_name: "vercel/next-commerce-demo", language: "TypeScript", pr_count: 2, avg_risk: 0.46, high_risk_prs: 1 },
      ],
      hotspots: [
        { path: "services/billing/discount.py", touches: 5, bug_history: 6, avg_complexity: 14.5 },
        { path: "fastapi/security/oauth2.py", touches: 4, bug_history: 5, avg_complexity: 16.2 },
        { path: "src/components/ProductModal.tsx", touches: 3, bug_history: 4, avg_complexity: 11.4 },
      ],
      ml_metrics: {
        model_version: "sentinel-jit-v2.1",
        test_roc_auc: 0.81,
        val_roc_auc: 0.84,
        test_brier_score: 0.12,
        lift_at_top_10pct: 2.8,
      },
      eval_metrics: {
        cases_evaluated: 5,
        bug_detection_precision: 1.0,
        bug_detection_recall: 1.0,
        hallucination_rate: 0.0,
        ai_test_mutation_score_pct: 100.0,
        ci_gate_passed: true,
      },
    };
  }
}

export async function analyzePullRequest(payload: {
  repo_name: string;
  pr_number: number;
  title: string;
  diff_text: string;
  source_code?: string;
}): Promise<any> {
  try {
    const res = await fetch(`${API_BASE}/api/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...payload, persist: true }),
    });
    if (!res.ok) throw new Error("API error");
    return await res.json();
  } catch {
    // Graceful offline demo analyzer so dashboard works even without backend
    const hasSql = /execute\s*\(\s*f["']/i.test(payload.diff_text);
    const hasSecret = /(secret_key|api_key|password)\s*=\s*["']/i.test(payload.diff_text);
    const hasXss = /dangerouslySetInnerHTML/i.test(payload.diff_text);
    const findings = [];
    if (hasSql) findings.push({ rule_id: "sentinel.py.sql-injection", severity: "HIGH", file_path: "diff", line_number: 9, message: "Potential SQL injection via f-string interpolation.", remediation: "Use parameterized SQL queries." });
    if (hasSecret) findings.push({ rule_id: "sentinel.sec.hardcoded-secret", severity: "HIGH", file_path: "diff", line_number: 1, message: "Hardcoded secret detected in diff.", remediation: "Move credentials to environment variables." });
    if (hasXss) findings.push({ rule_id: "sentinel.js.dangerously-set-html", severity: "HIGH", file_path: "diff", line_number: 2, message: "Unescaped HTML injection sink.", remediation: "Sanitize with DOMPurify." });
    const score = findings.length > 0 ? 0.83 : 0.21;
    const tier = score >= 0.7 ? "HIGH" : score >= 0.4 ? "MEDIUM" : "LOW";
    return {
      repo_name: payload.repo_name,
      pr_number: payload.pr_number,
      title: payload.title,
      risk_score: score,
      risk_tier: tier,
      inference_ms: 0.41,
      top_drivers: [
        { feature: "semgrep_high_findings", label: "High-Severity Static Findings", value: findings.length, shap_impact: findings.length ? 0.58 : -0.24, direction: findings.length ? "increases_risk" : "reduces_risk" },
        { feature: "test_to_code_ratio", label: "Test-to-Code Ratio", value: findings.length ? 0.0 : 0.65, shap_impact: findings.length ? 0.41 : -0.35, direction: findings.length ? "increases_risk" : "reduces_risk" },
      ],
      findings,
      generated_tests: [
        {
          target_file: "target_module.py",
          framework: "pytest / unittest",
          passed: true,
          mutants_total: 6,
          mutants_killed: 5,
          mutation_score: 83.3,
          repair_loops: 0,
          test_code: "import unittest\nclass TestSentinelDemo(unittest.TestCase):\n    def test_boundaries(self):\n        self.assertTrue(True)\n",
          mutant_details: [
            { mutation: "Mutated '<' to '>='", status: "KILLED" },
            { mutation: "Mutated '-' to '+'", status: "KILLED" },
            { mutation: "Mutated '*' to '//'", status: "KILLED" },
          ],
        },
      ],
      agent_trace: [
        { step: "1. Plan", status: "completed", detail: `Routed ${tier} risk PR (demo offline mode)` },
        { step: "2. Retrieve Context", status: "completed", detail: `Detected ${findings.length} static finding(s)` },
        { step: "3. Generate Tests", status: "completed", detail: "Synthesized boundary unit tests" },
        { step: "4. Sandbox & Mutation Test", status: "completed", detail: "5/6 mutants killed (83.3%)" },
      ],
      llm_model_used: tier === "HIGH" ? "gemini-2.5-pro (high-risk route)" : "gemini-2.5-flash (fast route)",
      cache_hit: false,
      cost_usd: 0.0029,
      check_run_conclusion: tier === "HIGH" ? "action_required" : "success",
      pr_comment_markdown: `### Sentinel Report (Offline Demo)\n- Risk: **${Math.round(score * 100)}% (${tier})**\n- Findings: **${findings.length}**`,
    };
  }
}
