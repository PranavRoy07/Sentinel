from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse

from app.agent import run_sentinel_agent
from app.config import ALLOWED_ORIGINS, EVALS_RESULT_PATH, METRICS_ARTIFACT_PATH
from app.db import get_connection, init_db
from app.parser import parse_unified_diff
from app.risk_model import risk_model_service
from app.schemas import AnalyzeRequest, AnalyzeResponse
from app.seed import seed_database
from app.webhook import record_webhook_delivery, verify_github_signature

app = FastAPI(
    title="Sentinel — AI Pull-Request Risk & Test-Gap Intelligence API",
    version="2.1.0",
    description="Scores pull requests for defect risk with SHAP, generates unit tests via an AI agent, and verifies them with AST mutation testing.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

METRICS_STATE = {
    "requests_total": 0,
    "analyses_total": 0,
    "webhooks_received": 0,
    "webhooks_deduplicated": 0,
    "start_time": time.time(),
}


@app.on_event("startup")
def on_startup() -> None:
    init_db()
    seed_database()


@app.middleware("http")
async def track_metrics(request: Request, call_next: Any) -> Any:
    METRICS_STATE["requests_total"] += 1
    t0 = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    response.headers["X-Sentinel-Latency-Ms"] = str(elapsed_ms)
    return response


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "service": "sentinel-api",
        "model_version": risk_model_service.version,
        "uptime_seconds": round(time.time() - METRICS_STATE["start_time"], 1),
    }


@app.get("/metrics", response_class=PlainTextResponse)
def prometheus_metrics() -> str:
    return (
        "# HELP sentinel_requests_total Total HTTP requests handled\n"
        "# TYPE sentinel_requests_total counter\n"
        f"sentinel_requests_total {METRICS_STATE['requests_total']}\n"
        "# HELP sentinel_analyses_total Total PR analyses executed\n"
        "# TYPE sentinel_analyses_total counter\n"
        f"sentinel_analyses_total {METRICS_STATE['analyses_total']}\n"
        "# HELP sentinel_webhooks_received Total GitHub webhooks received\n"
        "# TYPE sentinel_webhooks_received counter\n"
        f"sentinel_webhooks_received {METRICS_STATE['webhooks_received']}\n"
        "# HELP sentinel_webhooks_deduplicated Duplicate webhook deliveries safely dropped\n"
        "# TYPE sentinel_webhooks_deduplicated counter\n"
        f"sentinel_webhooks_deduplicated {METRICS_STATE['webhooks_deduplicated']}\n"
    )


@app.get("/api/prs")
def list_prs(risk_tier: str | None = None, repo: str | None = None) -> dict[str, Any]:
    conn = get_connection()
    try:
        query = (
            "SELECT p.*, r.full_name AS repo_name, "
            "(SELECT COUNT(*) FROM findings f WHERE f.pr_id = p.id) AS findings_count, "
            "(SELECT mutation_score FROM generated_tests gt WHERE gt.pr_id = p.id LIMIT 1) AS mutation_score, "
            "(SELECT top_drivers_json FROM risk_scores rs WHERE rs.pr_id = p.id ORDER BY rs.id DESC LIMIT 1) AS top_drivers_json "
            "FROM pull_requests p JOIN repos r ON r.id = p.repo_id WHERE 1=1 "
        )
        params: list[Any] = []
        if risk_tier and risk_tier.upper() in {"HIGH", "MEDIUM", "LOW"}:
            query += "AND p.risk_tier = ? "
            params.append(risk_tier.upper())
        if repo:
            query += "AND r.full_name = ? "
            params.append(repo)
        query += "ORDER BY p.created_at DESC"
        rows = conn.execute(query, params).fetchall()
        items = []
        for row in rows:
            d = dict(row)
            d["top_drivers"] = json.loads(d.pop("top_drivers_json") or "[]")
            items.append(d)
        return {"items": items, "total": len(items)}
    finally:
        conn.close()


@app.get("/api/prs/{pr_id}")
def get_pr_detail(pr_id: int) -> dict[str, Any]:
    conn = get_connection()
    try:
        pr = conn.execute(
            "SELECT p.*, r.full_name AS repo_name FROM pull_requests p "
            "JOIN repos r ON r.id = p.repo_id WHERE p.id = ?",
            (pr_id,),
        ).fetchone()
        if not pr:
            raise HTTPException(status_code=404, detail="Pull request not found")
        findings = [dict(r) for r in conn.execute("SELECT * FROM findings WHERE pr_id = ?", (pr_id,)).fetchall()]
        files = [dict(r) for r in conn.execute("SELECT * FROM file_changes WHERE pr_id = ?", (pr_id,)).fetchall()]
        tests = [dict(r) for r in conn.execute("SELECT * FROM generated_tests WHERE pr_id = ?", (pr_id,)).fetchall()]
        traces = [dict(r) for r in conn.execute("SELECT * FROM llm_traces WHERE pr_id = ?", (pr_id,)).fetchall()]
        rs = conn.execute("SELECT * FROM risk_scores WHERE pr_id = ? ORDER BY id DESC LIMIT 1", (pr_id,)).fetchone()
        out = dict(pr)
        out["findings"] = findings
        out["files"] = files
        out["generated_tests"] = tests
        out["llm_traces"] = traces
        out["top_drivers"] = json.loads(rs["top_drivers_json"]) if rs else []
        out["model_version"] = rs["model_version"] if rs else risk_model_service.version
        return out
    finally:
        conn.close()


@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze_pr(req: AnalyzeRequest) -> AnalyzeResponse:
    METRICS_STATE["analyses_total"] += 1
    parsed = parse_unified_diff(req.diff_text)
    feature_map = {
        "lines_added": float(parsed["lines_added"]),
        "lines_deleted": float(parsed["lines_deleted"]),
        "files_touched": float(parsed["files_touched"]),
        "cyclomatic_complexity": float(parsed["cyclomatic_complexity"]),
        "test_to_code_ratio": float(parsed["test_to_code_ratio"]),
        "author_experience_prs": float(req.author_experience_prs),
        "file_bug_history": float(req.file_bug_history),
        "semgrep_high_findings": float(parsed["semgrep_high_findings"]),
        "semgrep_medium_findings": float(parsed["semgrep_medium_findings"]),
        "touches_core_module": float(parsed["touches_core_module"]),
    }

    risk = risk_model_service.predict(feature_map)
    agent_out = run_sentinel_agent(req.diff_text, parsed, risk, source_code=req.source_code)

    conclusion = "action_required" if risk["risk_tier"] == "HIGH" else "success"
    top_driver_md = "\n".join(
        f"- **{d['label']}**: value `{d['value']}` (SHAP `{d['shap_impact']:+.3f}`)"
        for d in risk["top_drivers"][:3]
    )
    mut_summary = (
        f"{agent_out['generated_tests'][0]['mutants_killed']}/{agent_out['generated_tests'][0]['mutants_total']} "
        f"mutants killed ({agent_out['generated_tests'][0]['mutation_score']}%)"
        if agent_out["generated_tests"]
        else "N/A"
    )
    pr_comment = (
        f"### Sentinel PR Risk & Test-Gap Report\n"
        f"- **Risk Score:** `{int(round(risk['probability'] * 100))}%` (**{risk['risk_tier']}**)\n"
        f"- **Static Findings:** `{len(parsed['findings'])}`\n"
        f"- **Mutation-Verified AI Tests:** `{mut_summary}`\n\n"
        f"#### Top SHAP Risk Drivers\n{top_driver_md}"
    )

    pr_id: int | None = None
    if req.persist:
        now = datetime.now(timezone.utc).isoformat()
        conn = get_connection()
        try:
            conn.execute(
                "INSERT OR IGNORE INTO repos (full_name, default_branch, language, risk_threshold, created_at) "
                "VALUES (?, 'main', 'Python', 0.70, ?)",
                (req.repo_name, now),
            )
            repo_id = int(conn.execute("SELECT id FROM repos WHERE full_name = ?", (req.repo_name,)).fetchone()["id"])
            # Upsert PR number if already exists
            existing = conn.execute(
                "SELECT id FROM pull_requests WHERE repo_id = ? AND pr_number = ?",
                (repo_id, req.pr_number),
            ).fetchone()
            if existing:
                pr_id = int(existing["id"])
                conn.execute(
                    "UPDATE pull_requests SET title=?, author=?, branch=?, lines_added=?, lines_deleted=?, "
                    "files_changed=?, risk_score=?, risk_tier=?, diff_text=?, created_at=? WHERE id=?",
                    (
                        req.title, req.author, req.branch, parsed["lines_added"], parsed["lines_deleted"],
                        parsed["files_touched"], risk["probability"], risk["risk_tier"], req.diff_text, now, pr_id,
                    ),
                )
                conn.execute("DELETE FROM findings WHERE pr_id = ?", (pr_id,))
                conn.execute("DELETE FROM generated_tests WHERE pr_id = ?", (pr_id,))
            else:
                cur = conn.execute(
                    "INSERT INTO pull_requests (repo_id, pr_number, title, author, branch, status, lines_added, "
                    "lines_deleted, files_changed, risk_score, risk_tier, diff_text, created_at) "
                    "VALUES (?, ?, ?, ?, ?, 'open', ?, ?, ?, ?, ?, ?, ?)",
                    (
                        repo_id, req.pr_number, req.title, req.author, req.branch,
                        parsed["lines_added"], parsed["lines_deleted"], parsed["files_touched"],
                        risk["probability"], risk["risk_tier"], req.diff_text, now,
                    ),
                )
                pr_id = int(cur.lastrowid)

            for f in parsed["findings"]:
                conn.execute(
                    "INSERT INTO findings (pr_id, rule_id, severity, file_path, line_number, message, remediation) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (pr_id, f["rule_id"], f["severity"], f["file_path"], f["line_number"], f["message"], f["remediation"]),
                )
            conn.execute(
                "INSERT INTO risk_scores (pr_id, model_version, probability, top_drivers_json, inference_ms, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (pr_id, risk["model_version"], risk["probability"], json.dumps(risk["top_drivers"]), risk["inference_ms"], now),
            )
            for gt in agent_out["generated_tests"]:
                conn.execute(
                    "INSERT INTO generated_tests (pr_id, target_file, framework, test_code, passed, mutants_total, "
                    "mutants_killed, mutation_score, repair_loops, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        pr_id, gt["target_file"], gt["framework"], gt["test_code"], int(gt["passed"]),
                        gt["mutants_total"], gt["mutants_killed"], gt["mutation_score"], gt["repair_loops"], now,
                    ),
                )
            conn.execute(
                "INSERT INTO llm_traces (pr_id, model_name, prompt_version, cache_hit, prompt_tokens, completion_tokens, "
                "cost_usd, latency_ms, created_at) VALUES (?, ?, 'v2.1-mut-guard', ?, ?, ?, ?, ?, ?)",
                (
                    pr_id, agent_out["llm_model_used"], int(agent_out["cache_hit"]),
                    agent_out["prompt_tokens"], agent_out["completion_tokens"],
                    agent_out["cost_usd"], agent_out["latency_ms"], now,
                ),
            )
            conn.commit()
        finally:
            conn.close()

    return AnalyzeResponse(
        pr_id=pr_id,
        repo_name=req.repo_name,
        pr_number=req.pr_number,
        title=req.title,
        risk_score=risk["probability"],
        risk_tier=risk["risk_tier"],
        inference_ms=risk["inference_ms"],
        features=feature_map,
        top_drivers=risk["top_drivers"],
        findings=parsed["findings"],
        generated_tests=agent_out["generated_tests"],
        agent_trace=agent_out["agent_trace"],
        llm_model_used=agent_out["llm_model_used"],
        cache_hit=agent_out["cache_hit"],
        cost_usd=agent_out["cost_usd"],
        check_run_conclusion=conclusion,
        pr_comment_markdown=pr_comment,
    )


@app.post("/webhooks/github")
async def github_webhook(
    request: Request,
    x_hub_signature_256: str | None = Header(default=None),
    x_github_delivery: str | None = Header(default=None),
    x_github_event: str = Header(default="pull_request"),
) -> dict[str, Any]:
    METRICS_STATE["webhooks_received"] += 1
    raw_body = await request.body()
    if not verify_github_signature(raw_body, x_hub_signature_256):
        raise HTTPException(status_code=401, detail="Invalid HMAC-SHA256 webhook signature")

    delivery_id = x_github_delivery or f"local-{int(time.time() * 1000)}"
    is_new, delivery = record_webhook_delivery(delivery_id, x_github_event, raw_body)
    if not is_new:
        METRICS_STATE["webhooks_deduplicated"] += 1
        return {"status": "ignored_duplicate", "duplicate": True, "delivery": delivery}

    payload = json.loads(raw_body.decode("utf-8"))
    pr_obj = payload.get("pull_request", {})
    repo_name = payload.get("repository", {}).get("full_name", "PranavRoy07/sentinel-demo")
    analysis = analyze_pr(
        AnalyzeRequest(
            repo_name=repo_name,
            pr_number=int(pr_obj.get("number", 999)),
            title=str(pr_obj.get("title", "Webhook PR")),
            author=str(pr_obj.get("user", {}).get("login", "github-bot")),
            branch=str(pr_obj.get("head", {}).get("ref", "feat/webhook")),
            diff_text=str(pr_obj.get("diff", "+def handler(x):\n+    return x + 1\n")),
            persist=True,
        )
    )
    return {
        "status": "processed",
        "duplicate": False,
        "delivery": delivery,
        "risk_score": analysis.risk_score,
        "risk_tier": analysis.risk_tier,
        "pr_id": analysis.pr_id,
    }


@app.get("/api/analytics/overview")
def analytics_overview() -> dict[str, Any]:
    conn = get_connection()
    try:
        total_prs = conn.execute("SELECT COUNT(*) FROM pull_requests").fetchone()[0]
        high_risk = conn.execute("SELECT COUNT(*) FROM pull_requests WHERE risk_tier = 'HIGH'").fetchone()[0]
        avg_mut = conn.execute(
            "SELECT COALESCE(AVG(mutation_score), 0) FROM generated_tests WHERE mutants_total > 0"
        ).fetchone()[0]
        total_findings = conn.execute("SELECT COUNT(*) FROM findings").fetchone()[0]
        cache_hits = conn.execute("SELECT COALESCE(SUM(cache_hit), 0) FROM llm_traces").fetchone()[0]
        total_traces = conn.execute("SELECT COUNT(*) FROM llm_traces").fetchone()[0]
        total_cost = conn.execute("SELECT COALESCE(SUM(cost_usd), 0) FROM llm_traces").fetchone()[0]
        avg_latency = conn.execute("SELECT COALESCE(AVG(latency_ms), 0) FROM llm_traces").fetchone()[0]

        repos = [
            dict(r)
            for r in conn.execute(
                "SELECT r.full_name, r.language, COUNT(p.id) AS pr_count, "
                "ROUND(AVG(p.risk_score), 3) AS avg_risk, "
                "SUM(CASE WHEN p.risk_tier='HIGH' THEN 1 ELSE 0 END) AS high_risk_prs "
                "FROM repos r LEFT JOIN pull_requests p ON p.repo_id = r.id GROUP BY r.id"
            ).fetchall()
        ]
        hotspots = [
            dict(r)
            for r in conn.execute(
                "SELECT fc.path, COUNT(*) AS touches, MAX(fc.bug_history_count) AS bug_history, "
                "ROUND(AVG(fc.cyclomatic_complexity), 1) AS avg_complexity "
                "FROM file_changes fc GROUP BY fc.path ORDER BY bug_history DESC, avg_complexity DESC LIMIT 6"
            ).fetchall()
        ]

        ml_metrics = (
            json.loads(METRICS_ARTIFACT_PATH.read_text(encoding="utf-8"))
            if METRICS_ARTIFACT_PATH.exists()
            else {}
        )
        eval_metrics = (
            json.loads(EVALS_RESULT_PATH.read_text(encoding="utf-8"))
            if EVALS_RESULT_PATH.exists()
            else {}
        )

        return {
            "kpis": {
                "total_prs": total_prs,
                "high_risk_prs": high_risk,
                "avg_mutation_score": round(float(avg_mut), 1),
                "total_findings": total_findings,
                "cache_hit_rate_pct": round((cache_hits / max(1, total_traces)) * 100.0, 1),
                "total_llm_cost_usd": round(float(total_cost), 4),
                "avg_agent_latency_ms": round(float(avg_latency), 1),
            },
            "repos": repos,
            "hotspots": hotspots,
            "ml_metrics": ml_metrics,
            "eval_metrics": eval_metrics,
        }
    finally:
        conn.close()
