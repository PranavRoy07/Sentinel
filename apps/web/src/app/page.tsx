"use client";

import { useEffect, useState } from "react";
import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  Code2,
  Cpu,
  FlaskConical,
  GitPullRequest,
  Play,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { ThemeControls } from "@/components/ThemeControls";
import { ShapChart } from "@/components/ShapChart";
import { analyzePullRequest, fetchAnalyticsOverview, fetchPrDetail, fetchPrs } from "@/lib/api";
import { ANALYZER_PRESETS, PullRequestItem } from "@/lib/demoData";

type TabId = "triage" | "analyzer" | "health" | "evals" | "ops";

export default function SentinelDashboard() {
  const [tab, setTab] = useState<TabId>("triage");
  const [prs, setPrs] = useState<PullRequestItem[]>([]);
  const [selectedPr, setSelectedPr] = useState<PullRequestItem | null>(null);
  const [overview, setOverview] = useState<any>(null);
  const [apiLive, setApiLive] = useState(false);
  const [tierFilter, setTierFilter] = useState<string>("ALL");

  // Live Analyzer state
  const [presetIdx, setPresetIdx] = useState(0);
  const [diffInput, setDiffInput] = useState(ANALYZER_PRESETS[0].diff_text);
  const [srcInput, setSrcInput] = useState(ANALYZER_PRESETS[0].source_code);
  const [prTitle, setPrTitle] = useState(ANALYZER_PRESETS[0].title);
  const [analyzing, setAnalyzing] = useState(false);
  const [analysisOut, setAnalysisOut] = useState<any>(null);

  useEffect(() => {
    (async () => {
      const [{ items, live }, ov] = await Promise.all([fetchPrs(), fetchAnalyticsOverview()]);
      setPrs(items);
      setApiLive(live);
      setOverview(ov);
      if (items.length > 0) {
        const detail = await fetchPrDetail(items[0].id);
        setSelectedPr(detail || items[0]);
      }
    })();
  }, []);

  const handleSelectPr = async (pr: PullRequestItem) => {
    const detail = await fetchPrDetail(pr.id);
    setSelectedPr(detail || pr);
  };

  const handleRunAnalyzer = async () => {
    setAnalyzing(true);
    try {
      const preset = ANALYZER_PRESETS[presetIdx] || ANALYZER_PRESETS[0];
      const out = await analyzePullRequest({
        repo_name: preset.repo_name,
        pr_number: preset.pr_number,
        title: prTitle,
        diff_text: diffInput,
        source_code: srcInput,
      });
      setAnalysisOut(out);
      const refreshed = await fetchPrs();
      setPrs(refreshed.items);
    } finally {
      setAnalyzing(false);
    }
  };

  const filteredPrs = prs.filter((p) => tierFilter === "ALL" || p.risk_tier === tierFilter);
  const kpis = overview?.kpis || {
    total_prs: prs.length,
    high_risk_prs: 3,
    avg_mutation_score: 85.1,
    total_findings: 4,
    cache_hit_rate_pct: 57.1,
    total_llm_cost_usd: 0.011,
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8">
      {/* Header */}
      <header className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-widest text-accent2">
            <ShieldCheck className="h-4 w-4" />
            <span>Sentinel v2.1 · Cross-Domain AI PR Intelligence</span>
            <span
              className={`ml-2 inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[11px] ${
                apiLive
                  ? "bg-emerald-500/15 text-emerald-400"
                  : "bg-amber-500/15 text-amber-300"
              }`}
            >
              <span className="h-1.5 w-1.5 rounded-full bg-current animate-pulse" />
              {apiLive ? "FastAPI Live" : "Demo Mode (Seeded)"}
            </span>
          </div>
          <h1 className="mt-1 font-display text-2xl font-bold tracking-tight sm:text-3xl">
            AI Pull-Request Risk &amp; Test-Gap Intelligence
          </h1>
        </div>
        <ThemeControls />
      </header>

      {/* KPI Strip */}
      <section className="mb-6 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6 animate-in">
        {[
          { label: "Analyzed PRs", value: kpis.total_prs, sub: "3 tracked repos" },
          { label: "High-Risk PRs", value: kpis.high_risk_prs, sub: "Score ≥ 70%" },
          { label: "Avg Mutation Score", value: `${kpis.avg_mutation_score}%`, sub: "Target ≥ 60%" },
          { label: "ML Test ROC-AUC", value: overview?.ml_metrics?.test_roc_auc ?? "0.81", sub: "Time-split JIT" },
          { label: "LLM Cache Hit", value: `${kpis.cache_hit_rate_pct}%`, sub: `$${kpis.total_llm_cost_usd} spent` },
          {
            label: "Eval CI Gate",
            value: overview?.eval_metrics?.ci_gate_passed === false ? "FAIL" : "PASS",
            sub: `Recall ${Math.round((overview?.eval_metrics?.bug_detection_recall ?? 1) * 100)}%`,
          },
        ].map((item) => (
          <div key={item.label} className="glass-card rounded-2xl p-4">
            <div className="text-xs text-muted">{item.label}</div>
            <div className="mt-1 font-display text-2xl font-bold text-fg">{item.value}</div>
            <div className="mt-0.5 text-[11px] text-accent2">{item.sub}</div>
          </div>
        ))}
      </section>

      {/* Navigation Tabs */}
      <nav className="mb-6 flex flex-wrap gap-2">
        {[
          { id: "triage", label: "PR Triage & SHAP", icon: GitPullRequest },
          { id: "analyzer", label: "Live PR Analyzer & Mutation Lab", icon: Sparkles },
          { id: "health", label: "Repo Health & Hotspots", icon: Activity },
          { id: "evals", label: "QA & LLM Evals", icon: FlaskConical },
          { id: "ops", label: "Observability & Architecture", icon: Cpu },
        ].map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => setTab(id as TabId)}
            className={`inline-flex items-center gap-2 rounded-xl border px-3.5 py-2 text-sm font-medium transition ${
              tab === id
                ? "border-accent bg-accent/15 text-fg shadow-sm"
                : "border-borderc bg-panel text-muted hover:text-fg"
            }`}
          >
            <Icon className="h-4 w-4 text-accent" />
            {label}
          </button>
        ))}
      </nav>

      {/* TAB 1: PR TRIAGE & SHAP */}
      {tab === "triage" && (
        <div className="grid gap-5 lg:grid-cols-12 animate-in">
          <div className="lg:col-span-5 space-y-3">
            <div className="flex items-center gap-2">
              {["ALL", "HIGH", "MEDIUM", "LOW"].map((tier) => (
                <button
                  key={tier}
                  onClick={() => setTierFilter(tier)}
                  className={`rounded-lg border px-2.5 py-1 text-xs font-semibold ${
                    tierFilter === tier
                      ? "border-accent bg-accent/20 text-fg"
                      : "border-borderc bg-panel text-muted"
                  }`}
                >
                  {tier}
                </button>
              ))}
            </div>
            <div className="space-y-2.5">
              {filteredPrs.map((pr) => {
                const active = selectedPr?.id === pr.id;
                const badge =
                  pr.risk_tier === "HIGH"
                    ? "bg-rose-500/20 text-rose-300 border-rose-500/40"
                    : pr.risk_tier === "MEDIUM"
                    ? "bg-amber-500/20 text-amber-300 border-amber-500/40"
                    : "bg-emerald-500/20 text-emerald-300 border-emerald-500/40";
                return (
                  <button
                    key={pr.id}
                    onClick={() => handleSelectPr(pr)}
                    className={`w-full text-left rounded-2xl border p-4 transition ${
                      active
                        ? "border-accent bg-panel2 shadow-lg"
                        : "border-borderc bg-panel hover:border-accent/60"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-mono text-xs text-muted">
                        {pr.repo_name} #{pr.pr_number}
                      </span>
                      <span className={`rounded-full border px-2 py-0.5 text-[11px] font-bold ${badge}`}>
                        {Math.round(pr.risk_score * 100)}% {pr.risk_tier}
                      </span>
                    </div>
                    <div className="mt-1.5 font-medium text-fg line-clamp-2">{pr.title}</div>
                    <div className="mt-2 flex items-center gap-3 text-xs text-muted">
                      <span className="text-emerald-400">+{pr.lines_added}</span>
                      <span className="text-rose-400">-{pr.lines_deleted}</span>
                      <span>{pr.files_changed} files</span>
                      {pr.mutation_score !== undefined && (
                        <span className="ml-auto font-mono text-accent2">
                          Mut: {pr.mutation_score}%
                        </span>
                      )}
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          <div className="lg:col-span-7 space-y-4">
            {selectedPr && (
              <>
                <div className="glass-card rounded-2xl p-5">
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <div className="font-mono text-xs text-accent2">
                        {selectedPr.repo_name} · #{selectedPr.pr_number} · {selectedPr.branch}
                      </div>
                      <h2 className="mt-1 font-display text-xl font-bold">{selectedPr.title}</h2>
                    </div>
                    <div className="rounded-xl border border-borderc bg-panel2 px-3.5 py-2 text-right">
                      <div className="text-[11px] text-muted">Defect Risk</div>
                      <div className="font-display text-2xl font-bold text-accent">
                        {Math.round(selectedPr.risk_score * 100)}%
                      </div>
                    </div>
                  </div>
                  <div className="mt-4">
                    <h3 className="mb-2 text-xs font-semibold uppercase tracking-wider text-muted">
                      Top SHAP Risk Drivers
                    </h3>
                    <ShapChart drivers={selectedPr.top_drivers || []} />
                  </div>
                </div>

                {selectedPr.findings && selectedPr.findings.length > 0 && (
                  <div className="glass-card rounded-2xl p-5">
                    <h3 className="mb-3 flex items-center gap-2 text-sm font-semibold text-rose-300">
                      <ShieldAlert className="h-4 w-4" />
                      Static Analysis Findings ({selectedPr.findings.length})
                    </h3>
                    <div className="space-y-2.5">
                      {selectedPr.findings.map((f, idx) => (
                        <div key={idx} className="rounded-xl border border-rose-500/30 bg-panel2 p-3 text-xs">
                          <div className="flex items-center justify-between font-mono">
                            <span className="font-semibold text-rose-300">{f.rule_id}</span>
                            <span className="text-muted">
                              {f.file_path}:{f.line_number}
                            </span>
                          </div>
                          <p className="mt-1 text-fg">{f.message}</p>
                          <p className="mt-1 text-accent2">Fix: {f.remediation}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                <div className="glass-card rounded-2xl p-5">
                  <h3 className="mb-2 flex items-center gap-2 text-sm font-semibold">
                    <Code2 className="h-4 w-4 text-accent" />
                    Unified Diff
                  </h3>
                  <pre className="overflow-x-auto rounded-xl border border-borderc bg-bg p-3 font-mono text-xs leading-relaxed">
                    {selectedPr.diff_text.split("\n").map((line, i) => (
                      <div
                        key={i}
                        className={
                          line.startsWith("+")
                            ? "text-emerald-400"
                            : line.startsWith("-")
                            ? "text-rose-400"
                            : "text-muted"
                        }
                      >
                        {line}
                      </div>
                    ))}
                  </pre>
                </div>

                {selectedPr.generated_tests && selectedPr.generated_tests.length > 0 && (
                  <div className="glass-card rounded-2xl p-5">
                    <div className="mb-2 flex items-center justify-between">
                      <h3 className="flex items-center gap-2 text-sm font-semibold text-accent2">
                        <CheckCircle2 className="h-4 w-4" />
                        Mutation-Verified AI Test ({selectedPr.generated_tests[0].framework})
                      </h3>
                      <span className="rounded-lg bg-emerald-500/15 px-2.5 py-1 font-mono text-xs text-emerald-300">
                        {selectedPr.generated_tests[0].mutants_killed}/
                        {selectedPr.generated_tests[0].mutants_total} mutants killed (
                        {selectedPr.generated_tests[0].mutation_score}%)
                      </span>
                    </div>
                    <pre className="overflow-x-auto rounded-xl border border-borderc bg-bg p-3 font-mono text-xs text-fg">
                      {selectedPr.generated_tests[0].test_code}
                    </pre>
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      )}

      {/* TAB 2: LIVE PR ANALYZER & MUTATION LAB */}
      {tab === "analyzer" && (
        <div className="grid gap-5 lg:grid-cols-12 animate-in">
          <div className="lg:col-span-6 glass-card rounded-2xl p-5 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="font-display text-lg font-bold">Live PR Risk &amp; AST Mutation Lab</h2>
              <span className="text-xs text-muted">Calls POST /api/analyze</span>
            </div>
            <div className="flex flex-wrap gap-2">
              {ANALYZER_PRESETS.map((p, idx) => (
                <button
                  key={p.label}
                  onClick={() => {
                    setPresetIdx(idx);
                    setPrTitle(p.title);
                    setDiffInput(p.diff_text);
                    setSrcInput(p.source_code);
                  }}
                  className={`rounded-lg border px-2.5 py-1.5 text-xs ${
                    presetIdx === idx
                      ? "border-accent bg-accent/15 text-fg"
                      : "border-borderc bg-panel2 text-muted"
                  }`}
                >
                  Preset {idx + 1}: {p.label.split("(")[0].trim()}
                </button>
              ))}
            </div>
            <div>
              <label className="mb-1 block text-xs text-muted">PR Title</label>
              <input
                value={prTitle}
                onChange={(e) => setPrTitle(e.target.value)}
                className="w-full rounded-xl border border-borderc bg-bg px-3 py-2 text-sm text-fg outline-none focus:border-accent"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs text-muted">Unified Diff</label>
              <textarea
                rows={7}
                value={diffInput}
                onChange={(e) => setDiffInput(e.target.value)}
                className="w-full rounded-xl border border-borderc bg-bg p-3 font-mono text-xs text-fg outline-none focus:border-accent"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs text-muted">
                Optional Python Module Source (for real AST mutation execution)
              </label>
              <textarea
                rows={5}
                value={srcInput}
                onChange={(e) => setSrcInput(e.target.value)}
                className="w-full rounded-xl border border-borderc bg-bg p-3 font-mono text-xs text-fg outline-none focus:border-accent"
              />
            </div>
            <button
              onClick={handleRunAnalyzer}
              disabled={analyzing}
              className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-accent px-4 py-2.5 text-sm font-semibold text-white transition hover:opacity-90 disabled:opacity-50"
            >
              <Play className="h-4 w-4" />
              {analyzing ? "Running ML + Agent + AST Mutation Sandbox..." : "Run Sentinel Pipeline"}
            </button>
          </div>

          <div className="lg:col-span-6 space-y-4">
            {!analysisOut ? (
              <div className="glass-card flex h-full min-h-[340px] flex-col items-center justify-center rounded-2xl p-8 text-center">
                <Sparkles className="h-10 w-10 text-accent mb-3" />
                <h3 className="font-display text-lg font-semibold">Ready to inspect any pull request</h3>
                <p className="mt-1 max-w-md text-sm text-muted">
                  Click <b>Run Sentinel Pipeline</b> to compute calibrated defect risk, SHAP feature attributions, Semgrep static findings, and live AST mutation-killed unit tests.
                </p>
              </div>
            ) : (
              <>
                <div className="glass-card rounded-2xl p-5">
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="text-xs text-muted">Predicted Defect Probability</div>
                      <div className="font-display text-3xl font-bold text-accent">
                        {Math.round(analysisOut.risk_score * 100)}% ({analysisOut.risk_tier})
                      </div>
                    </div>
                    <div className="text-right font-mono text-xs text-muted">
                      <div>Inference: {analysisOut.inference_ms} ms</div>
                      <div>Model: {analysisOut.llm_model_used}</div>
                      <div>Cache Hit: {analysisOut.cache_hit ? "YES ($0)" : `NO ($${analysisOut.cost_usd})`}</div>
                    </div>
                  </div>
                  <div className="mt-4">
                    <ShapChart drivers={analysisOut.top_drivers || []} />
                  </div>
                </div>

                <div className="glass-card rounded-2xl p-5">
                  <h3 className="mb-2 text-xs font-semibold uppercase tracking-wider text-muted">
                    LangGraph Agent Execution Trace
                  </h3>
                  <div className="space-y-2">
                    {(analysisOut.agent_trace || []).map((t: any, i: number) => (
                      <div key={i} className="flex items-start gap-2 rounded-lg bg-panel2 px-3 py-2 text-xs">
                        <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-emerald-400" />
                        <div>
                          <span className="font-semibold text-fg">{t.step}:</span>{" "}
                          <span className="text-muted">{t.detail}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {analysisOut.generated_tests?.[0] && (
                  <div className="glass-card rounded-2xl p-5">
                    <div className="mb-2 flex items-center justify-between text-sm font-semibold">
                      <span>AST Mutation Results</span>
                      <span className="font-mono text-emerald-400">
                        {analysisOut.generated_tests[0].mutants_killed}/
                        {analysisOut.generated_tests[0].mutants_total} killed (
                        {analysisOut.generated_tests[0].mutation_score}%)
                      </span>
                    </div>
                    <div className="mb-3 flex flex-wrap gap-1.5">
                      {(analysisOut.generated_tests[0].mutant_details || []).map((m: any, i: number) => (
                        <span
                          key={i}
                          className={`rounded-md px-2 py-1 font-mono text-[11px] ${
                            m.status === "KILLED"
                              ? "bg-emerald-500/15 text-emerald-300"
                              : "bg-amber-500/15 text-amber-300"
                          }`}
                        >
                          {m.status}: {m.mutation}
                        </span>
                      ))}
                    </div>
                    <pre className="overflow-x-auto rounded-xl border border-borderc bg-bg p-3 font-mono text-xs">
                      {analysisOut.generated_tests[0].test_code}
                    </pre>
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      )}

      {/* TAB 3: REPO HEALTH & HOTSPOTS */}
      {tab === "health" && (
        <div className="grid gap-5 lg:grid-cols-2 animate-in">
          <div className="glass-card rounded-2xl p-5">
            <h2 className="mb-4 font-display text-lg font-bold">Tracked Repositories (dbt dim_repos)</h2>
            <div className="space-y-3">
              {(overview?.repos || []).map((r: any) => (
                <div key={r.full_name} className="rounded-xl border border-borderc bg-panel2 p-4">
                  <div className="flex items-center justify-between">
                    <span className="font-mono font-semibold text-fg">{r.full_name}</span>
                    <span className="rounded-md bg-accent/15 px-2 py-0.5 text-xs text-accent">
                      {r.language}
                    </span>
                  </div>
                  <div className="mt-2 grid grid-cols-3 gap-2 text-xs text-muted">
                    <div>PRs: <b className="text-fg">{r.pr_count}</b></div>
                    <div>Avg Risk: <b className="text-fg">{Math.round((r.avg_risk || 0) * 100)}%</b></div>
                    <div>High Risk: <b className="text-rose-400">{r.high_risk_prs}</b></div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="glass-card rounded-2xl p-5">
            <h2 className="mb-4 font-display text-lg font-bold">Defect Hotspot Files</h2>
            <div className="space-y-2.5">
              {(overview?.hotspots || []).map((h: any) => (
                <div key={h.path} className="flex items-center justify-between rounded-xl border border-borderc bg-panel2 px-4 py-3 text-xs">
                  <div>
                    <div className="font-mono font-semibold text-fg">{h.path}</div>
                    <div className="text-muted">Complexity: {h.avg_complexity} · Touches: {h.touches}</div>
                  </div>
                  <span className="rounded-lg bg-rose-500/15 px-2.5 py-1 font-mono font-semibold text-rose-300">
                    {h.bug_history} past bugs
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* TAB 4: QA & LLM EVALS */}
      {tab === "evals" && (
        <div className="glass-card rounded-2xl p-6 animate-in space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="font-display text-lg font-bold">Golden Eval Suite &amp; CI Quality Gate</h2>
              <p className="text-xs text-muted">
                Automated evaluation harness (`evals/run_evals.py`) blocks merges if recall, precision, or mutation score regresses.
              </p>
            </div>
            <span className="rounded-xl bg-emerald-500/20 px-3 py-1.5 font-mono text-xs font-bold text-emerald-300">
              CI GATE: {overview?.eval_metrics?.ci_gate_passed === false ? "BLOCKED" : "PASSED"}
            </span>
          </div>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            <div className="rounded-xl bg-panel2 p-4">
              <div className="text-xs text-muted">Bug Recall</div>
              <div className="mt-1 font-display text-2xl font-bold text-emerald-400">
                {Math.round((overview?.eval_metrics?.bug_detection_recall ?? 1) * 100)}%
              </div>
            </div>
            <div className="rounded-xl bg-panel2 p-4">
              <div className="text-xs text-muted">Precision</div>
              <div className="mt-1 font-display text-2xl font-bold text-accent">
                {Math.round((overview?.eval_metrics?.bug_detection_precision ?? 1) * 100)}%
              </div>
            </div>
            <div className="rounded-xl bg-panel2 p-4">
              <div className="text-xs text-muted">Hallucination Rate</div>
              <div className="mt-1 font-display text-2xl font-bold text-accent2">
                {Math.round((overview?.eval_metrics?.hallucination_rate ?? 0) * 100)}%
              </div>
            </div>
            <div className="rounded-xl bg-panel2 p-4">
              <div className="text-xs text-muted">AST Mutation Score</div>
              <div className="mt-1 font-display text-2xl font-bold text-fg">
                {overview?.eval_metrics?.ai_test_mutation_score_pct ?? 100}%
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TAB 5: OBSERVABILITY & ARCHITECTURE */}
      {tab === "ops" && (
        <div className="grid gap-5 lg:grid-cols-2 animate-in">
          <div className="glass-card rounded-2xl p-5 space-y-3">
            <h2 className="font-display text-lg font-bold">SLOs &amp; Cost Optimization</h2>
            <ul className="space-y-2 text-sm text-muted">
              <li className="flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                <span>Webhook HMAC-SHA256 + Delivery ID Idempotency (0 duplicates under replay)</span>
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                <span>Two-tier LLM Router (Fast model for Low/Med, Pro model for High Risk)</span>
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                <span>Diff-hash response cache cuts repeat PR token spend to $0.00</span>
              </li>
              <li className="flex items-center gap-2">
                <AlertTriangle className="h-4 w-4 text-amber-400" />
                <span>Prometheus metrics live at <code className="font-mono text-fg">GET /metrics</code></span>
              </li>
            </ul>
          </div>
          <div className="glass-card rounded-2xl p-5 space-y-3">
            <h2 className="font-display text-lg font-bold">8-Phase Capstone Completion</h2>
            <div className="grid grid-cols-2 gap-2 text-xs">
              {[
                "P0: Monorepo & ADR-001",
                "P1: Webhook + Diff + Semgrep",
                "P2: JIT ML Model + SHAP",
                "P3: Agent + AST Mutation Lab",
                "P4: Multi-Theme Next.js UI",
                "P5: Unit, Contract, Eval & k6",
                "P6: dbt Marts & Metrics",
                "P7: CI/CD, Docker, Fly/Render",
              ].map((p) => (
                <div key={p} className="flex items-center gap-2 rounded-lg bg-panel2 px-3 py-2 text-fg">
                  <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                  <span>{p}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
