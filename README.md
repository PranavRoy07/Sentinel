# Sentinel — AI Pull-Request Risk & Test-Gap Intelligence Platform

![CI](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)
![Python](https://img.shields.io/badge/Backend-FastAPI%20%7C%20Python%203.11-009688)
![Next.js](https://img.shields.io/badge/Frontend-Next.js%2014%20%7C%20TypeScript%20%7C%20Tailwind-111827)
![ML](https://img.shields.io/badge/ML-JIT%20Defect%20Model%20%2B%20SHAP-7C3AED)

**Sentinel** is an end-to-end full-stack GitHub App and engineering-intelligence platform that:
1. **Scores every pull request** for defect probability using a time-split Just-In-Time (JIT) ML model with exact per-PR **SHAP risk drivers**.
2. **Detects static security & reliability issues** (SQL injection, hardcoded secrets, XSS sinks, unsafe subprocess, broad `except`) on unified diffs.
3. **Generates targeted unit tests** via a 5-step LangGraph-style agent with two-tier model routing and diff-hash caching.
4. **Proves generated tests work** using a real **Python AST mutation testing engine** — shipping only tests that pass and kill mutants.
5. **Surfaces live analytics** via a multi-theme (5 themes, 4 font pairings) Next.js dashboard, `dbt` marts, and Prometheus `/metrics`.

---

## System Architecture

```mermaid
flowchart LR
    GH[GitHub PR Webhook] --> API[FastAPI Ingest\nHMAC-SHA256 + Idempotency]
    API --> PARSE[Diff Parser + Semgrep Rules]
    PARSE --> ML[JIT Risk Model + SHAP]
    ML --> AGENT[5-Step AI Test Agent\nRouter + Diff Cache]
    AGENT --> MUT[Sandbox + AST Mutation Tester]
    MUT --> DB[(SQLite / Postgres)]
    DB --> DBT[dbt Marts + Analytics]
    DB --> WEB[Next.js Multi-Theme Dashboard]
```

## Monorepo Structure

```text
sentinel/
├─ apps/web/              # Next.js 14 App Router + TypeScript + Tailwind (5 themes, 4 fonts)
├─ services/api/          # FastAPI backend, HMAC webhooks, diff parser, AST mutation sandbox, tests
├─ ml/                    # Time-split JIT defect model trainer, artifacts & MODEL_CARD.md
├─ analytics/             # dbt project (staging -> marts + schema tests) & SQL runner
├─ evals/                 # Golden PR eval set, CI quality gate & k6 webhook load test
├─ docs/                  # ADR-001 architecture doc & analytics write-up
├─ infra/                 # fly.toml, render.yaml, Kubernetes deployment manifest
├─ demo/index.html        # Zero-install standalone HTML preview
└─ .github/workflows/     # ci.yml, eval.yml, deploy.yml
```

---

## Run Locally in VS Code (Windows — Zero External Setup)

### 1. Backend API + ML Model (Terminal 1)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r services/api/requirements.txt
python ml/train.py
cd services/api
uvicorn app.main:app --reload --port 8000
```
API docs open at `http://localhost:8000/docs` and Prometheus metrics at `http://localhost:8000/metrics`.

### 2. Next.js Dashboard (Terminal 2)
```powershell
cd apps/web
npm install
npm run dev
```
Open `http://localhost:3000` (includes 5 live themes, 4 font pairings, seeded demo repos, and Live PR Analyzer + AST Mutation Lab).

### 3. Run Automated Tests, Golden Eval Gate & dbt Analytics (Terminal 3)
```powershell
python -m unittest discover -s services/api/tests -v
python evals/run_evals.py
python analytics/run_analytics.py
```

---

## Verified Quality Benchmarks
- **Backend Unit & Contract Suite:** 6/6 passing (HMAC-SHA256 auth, zero duplicate jobs on webhook replay, OpenAPI contract validation, real AST mutation execution)
- **Golden Eval Suite (`evals/run_evals.py`):** 100% precision, 100% recall, 0% hallucination rate, 100% AST mutation kill score on benchmark module, CI gate `PASS`
- **Analytics Data Quality (`analytics/run_analytics.py`):** All `dbt` schema assertions passing
