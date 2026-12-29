<div align="center">

<img src="docs/assets/sentinel-banner.svg" alt="Sentinel — AI Pull-Request Risk & Test-Gap Intelligence Platform" width="100%" />

<br />

**🚀 [Launch Live Dashboard (Vercel)](https://web-tau-flax-48.vercel.app/)** &nbsp;·&nbsp; **📡 [Live FastAPI Backend (Render)](https://sentinel-api-k8xm.onrender.com/)** &nbsp;·&nbsp; **💻 [GitHub Repository](https://github.com/PranavRoy07/Sentinel)** &nbsp;·&nbsp; **📘 [Architecture ADR-001](docs/ADR-001.md)**

<br />

`⚡ FASTAPI LIVE` &nbsp; `🧠 ML ROC-AUC: 0.8056` &nbsp; `🎯 TOP-10% LIFT: 3.14×` &nbsp; `🧬 AST MUTATION: 5/5 KILLED` &nbsp; `✅ EVAL CI GATE: PASS` &nbsp; `🎨 5 THEMES · 4 FONTS`

</div>

<img src="docs/assets/sentinel-divider.svg" alt="divider" width="100%" />

## 🎯 Why Sentinel Exists

Engineering teams merge dozens to hundreds of pull requests every week, yet production defects cluster heavily in a small slice of risky changes — large cross-module diffs, low test-to-code ratios, complex bug-hotspot files, and security antipatterns. Meanwhile, naive AI code-review bots flood PRs with unverified comments and shallow unit tests that pass trivially without catching real logic bugs.

**Sentinel** solves both problems in one end-to-end platform:
1. **Scores every PR before merge** using a chronologically trained Just-In-Time (JIT) defect model (`0.8056` Test ROC-AUC) with exact per-PR **SHAP risk drivers** so reviewers immediately see *why* a PR is risky.
2. **Scans diffs for static security & reliability flaws** (SQL injection, hardcoded secrets, XSS sinks, unsafe `subprocess`, broad `except`, mutable defaults).
3. **Synthesizes targeted unit tests** via a 5-step LangGraph-style agent with **two-tier model routing** and **diff-hash `$0` response caching**.
4. **Proves generated tests actually work** by executing them inside an isolated **Python AST Mutation Testing sandbox** — mutating operators/conditions (`+`↔`-`, `>`↔`<=`, `*`↔`//`) and verifying that the tests kill real mutants.
5. **Surfaces executive & QA intelligence** through a **5-theme / 4-font Next.js 14 dashboard**, `dbt` analytics marts, a golden CI eval gate, and Prometheus observability.

<img src="docs/assets/sentinel-divider.svg" alt="divider" width="100%" />

## 🌍 How Anyone Can Use Sentinel (3 Ways)

> **Designed for everyone to use immediately:** Whether you are a developer checking your own code, a team lead reviewing pull requests, a QA engineer auditing mutation scores, or an evaluator testing the platform — Sentinel works online in seconds with zero setup, connects to any GitHub repo via webhook, or self-hosts privately.

<table>
  <tr>
    <td width="33%" valign="top">
      <h3>🌐 1. Use Online Instantly</h3>
      <p><b>Best for:</b> Any developer, student, reviewer, or recruiter — <b>zero login, zero install</b>.</p>
      <ol>
        <li>Open <a href="https://web-tau-flax-48.vercel.app/"><b>Sentinel Live Dashboard</b></a>.<br/><sub><i>(Render free tier sleeps after 15 min idle — open <code>/health</code> on the Render URL once if the badge starts in Demo Mode.)</i></sub></li>
        <li>Click <b>Live PR Analyzer &amp; Mutation Lab</b>.</li>
        <li>Paste any <code>git diff</code> (and optional Python code) or click <b>Preset 1 / 2 / 3</b>.</li>
        <li>Click <b>Run Sentinel Pipeline</b> for live ML risk, SHAP bars, security fixes, and real AST mutant kills.</li>
        <li>Click a 2nd time to verify <b>Cache Hit: YES ($0)</b>.</li>
      </ol>
    </td>
    <td width="33%" valign="top">
      <h3>🔗 2. Connect Any GitHub Repo</h3>
      <p><b>Best for:</b> Teams &amp; open-source maintainers who want <b>automated PR analysis</b>.</p>
      <ol>
        <li>Open your GitHub repo → <b>Settings → Webhooks → Add webhook</b>.</li>
        <li><b>Payload URL:</b><br/>append <code>/webhooks/github</code> to:<br/><code>https://sentinel-api-k8xm.onrender.com/</code></li>
        <li><b>Content type:</b> <code>application/json</code></li>
        <li><b>Secret:</b> Set your shared HMAC-SHA256 secret.</li>
        <li><b>Events:</b> Select <b>Pull requests</b> and save.</li>
      </ol>
      <p>Every PR is HMAC-verified, deduplicated by <code>X-GitHub-Delivery</code>, scored, and logged live on the dashboard.</p>
    </td>
    <td width="33%" valign="top">
      <h3>🖥️ 3. Self-Host Privately</h3>
      <p><b>Best for:</b> Companies or teams with <b>private repositories</b> who want full local control.</p>
      <ol>
        <li>Clone the repository:<br/><code>git clone https://github.com/PranavRoy07/Sentinel</code></li>
        <li><b>One-command Docker start:</b><br/><code>docker compose up --build</code></li>
        <li>Or run directly in <b>VS Code</b> (SQLite zero-config default — see <a href="#run-locally-in-vs-code-windows--mac--linux">Local Setup</a> below).</li>
        <li>Deploy your own free cloud instance using <code>infra/render.yaml</code> + Vercel (<code>apps/web</code>).</li>
      </ol>
    </td>
  </tr>
</table>

### 👥 Who Uses Sentinel & How It Helps Every Role
| Role | Daily Workflow in Sentinel | Concrete Benefit |
| :--- | :--- | :--- |
| **Software Engineers** | Paste a `git diff` into **Live PR Analyzer** before opening a PR | Catches SQLi/XSS/secret bugs early and gets ready-to-paste, mutation-verified unit tests |
| **Code Reviewers & Tech Leads** | Filter **PR Triage & SHAP** by `HIGH` risk instead of reviewing blindly | Focuses review time on the riskiest 10% of PRs (`3.14×` defect lift) with clear SHAP explanations |
| **QA / SDET Engineers** | Audit **AST Mutation Results** & **QA & LLM Evals** | Proves AI-generated tests genuinely kill mutants and blocks quality regressions in CI |
| **Engineering Managers** | Inspect **Repo Health & Hotspots** (`dbt dim_repos`) & **SLOs** | Pinpoints recurring bug-hotspot files and tracks LLM token spend savings via diff-hash caching |

<img src="docs/assets/sentinel-divider.svg" alt="divider" width="100%" />

## 🎨 Live UI Showcase — All 5 Themes, 4 Font Pairings & 5 Views

<div align="center">
  <img src="docs/assets/sentinel-themes-strip.svg" alt="Sentinel 5 Live Themes and 4 Font Pairings" width="100%" />
</div>

<br />

Every screenshot below is captured directly from the live production deployment (**`https://web-tau-flax-48.vercel.app/`** connected to **`FASTAPI LIVE`** on Render):

| # | Dashboard View | Theme Used | Font Pairing Used | Live Output Highlight |
| :---: | :--- | :--- | :--- | :--- |
| **01** | **PR Triage & SHAP** | `Obsidian Cyber` | `Inter + JetBrains` | Live webhook PR `#99`, SHAP risk-driver bars, unified diff, KPIs (`0.8056` ROC-AUC, `87.3%` Avg Mutation) |
| **02** | **Live PR Analyzer & Mutation Lab** | `Violet Aurora` | `Inter + JetBrains` | Preset 1 SQLi + Discount Engine, `0.052 ms` inference, `Cache Hit: YES ($0)`, 5-step trace, **`5/5` AST mutants killed (`100%`)** |
| **03** | **Repo Health & Hotspots** | `Emerald Terminal` | `Space Grotesk + Fira` | Tracked repositories (`dbt dim_repos`) + Defect Hotspot Files ranked by past bug count & complexity |
| **04** | **QA & LLM Evals** | `Solarized Slate` | `Plus Jakarta + IBM` | Golden Eval Suite & CI Gate (`CI GATE: PASSED`, `100%` Recall, `100%` Precision, `0%` Hallucination, `100%` AST Mutation) |
| **05** | **Observability & Architecture** | `Daylight Editorial` | `Fraunces + Source` | SLOs & Cost Optimization checklist (HMAC-SHA256, 2-tier LLM router, `$0` cache, `/metrics`) + 8-Phase Completion (`P0`–`P7`) |

### 01 · PR Triage & SHAP — `Obsidian Cyber` · `Inter + JetBrains`
<img src="docs/assets/01-pr-triage-obsidian-cyber.png" alt="PR Triage & SHAP in Obsidian Cyber theme with Inter + JetBrains fonts" width="100%" />

### 02 · Live PR Analyzer & AST Mutation Lab — `Violet Aurora` · `Inter + JetBrains`
<img src="docs/assets/02-live-analyzer-mutation-lab-violet-aurora.png" alt="Live PR Analyzer & AST Mutation Lab in Violet Aurora theme with Inter + JetBrains fonts" width="100%" />

### 03 · Repo Health & Defect Hotspots — `Emerald Terminal` · `Space Grotesk + Fira`
<img src="docs/assets/03-repo-health-hotspots-emerald-terminal.png" alt="Repo Health & Hotspots in Emerald Terminal theme with Space Grotesk + Fira fonts" width="100%" />

### 04 · QA & LLM Evals CI Gate — `Solarized Slate` · `Plus Jakarta + IBM`
<img src="docs/assets/04-qa-llm-evals-solarized-slate.png" alt="QA & LLM Evals in Solarized Slate theme with Plus Jakarta + IBM fonts" width="100%" />

### 05 · Observability, SLOs & 8-Phase Architecture — `Daylight Editorial` · `Fraunces + Source`
<img src="docs/assets/05-observability-architecture-daylight-editorial.png" alt="Observability & Architecture in Daylight Editorial theme with Fraunces + Source fonts" width="100%" />

<img src="docs/assets/sentinel-divider.svg" alt="divider" width="100%" />

## ⚡ Animated Pipeline & System Architecture

<div align="center">
  <img src="docs/assets/sentinel-pipeline.svg" alt="Sentinel 5-Stage Animated Pipeline" width="100%" />
</div>

<details>
<summary><b>📐 Expand Interactive Mermaid Architecture Diagram</b></summary>

```mermaid
flowchart LR
    GH[GitHub PR Webhook / Web Analyzer] --> API[FastAPI Ingest\nHMAC-SHA256 + Delivery Idempotency]
    API --> PARSE[Unified Diff Parser + Static Rules\nComplexity · Churn · SQLi · XSS · Secrets]
    PARSE --> ML[JIT Defect Risk Model\nChronological Split + Exact SHAP]
    ML --> AGENT[5-Step AI Test Agent\n2-Tier Model Router + Diff-Hash Cache]
    AGENT --> MUT[Isolated Sandbox + AST Mutation Engine\nMutates Ops/Branches · Kills Real Mutants]
    MUT --> DB[(SQLite / PostgreSQL\n+ pgvector)]
    DB --> DBT[dbt Staging → Marts\nfct_pull_requests · dim_repos]
    DB --> WEB[Next.js 14 Dashboard\n5 Themes · 4 Fonts · Vercel]
    API --> OBS[Prometheus /metrics + Latency Headers]
```

</details>

<img src="docs/assets/sentinel-divider.svg" alt="divider" width="100%" />

## 📊 Verified ML, QA & Eval Benchmarks

<div align="center">
  <img src="docs/assets/sentinel-benchmarks.svg" alt="Sentinel Verified Radial Benchmarks" width="100%" />
</div>

<br />

| Domain | Metric | Target | Verified Result | Status |
| :--- | :--- | :---: | :---: | :---: |
| **ML Risk Model** | Chronological Test ROC-AUC | ≥ 0.75 | **`0.8056`** (Val: `0.8659`) | ✅ PASS |
| **ML Risk Model** | Precision Lift @ Top-10% Risk | ≥ 2.0× | **`3.14×`** (`61.1%` vs `19.4%` base) | ✅ PASS |
| **ML Calibration** | Held-Out Test Brier Score | < 0.20 | **`0.1229`** | ✅ PASS |
| **AI Test Quality** | Real AST Mutation Kill Score | ≥ 60% | **`100%`** (`5/5` killed live · `87.3%` avg) | ✅ PASS |
| **Golden Eval Gate** | Bug Detection Precision & Recall | ≥ 85% | **`100%` Precision · `100%` Recall** | ✅ PASS |
| **Hallucination Guard** | False-Positive / Hallucination Rate | < 10% | **`0.0%`** | ✅ PASS |
| **Webhook Security** | Replay Duplicate Jobs | 0 | **`0` duplicates** (live Render verified) | ✅ PASS |
| **Backend & Analytics** | Unit, Contract & `dbt` Quality Tests | 100% | **`6/6` API/Contract + `dbt` PASS** | ✅ PASS |

<img src="docs/assets/sentinel-divider.svg" alt="divider" width="100%" />

## 📡 Live REST API Reference

Base URL: **[`https://sentinel-api-k8xm.onrender.com/`](https://sentinel-api-k8xm.onrender.com/)** (or `http://localhost:8000` locally)

| Method | Path | Purpose |
| :--- | :--- | :--- |
| `GET` | `/health` | Service health, loaded ML model version, and uptime |
| `GET` | `/docs` | Interactive Swagger / OpenAPI 3.1 explorer |
| `GET` | `/metrics` | Prometheus counters (`sentinel_requests_total`, `sentinel_analyses_total`, webhook dedupe counts) |
| `GET` | `/api/prs` | List analyzed pull requests with optional `?risk_tier=HIGH&repo=...` filters |
| `GET` | `/api/prs/{pr_id}` | Full PR inspection payload (diff, SHAP drivers, findings, mutation-verified tests, LLM traces) |
| `POST` | `/api/analyze` | Run full live ML + SHAP + Semgrep + AI Agent + AST Mutation pipeline on any diff & source code |
| `POST` | `/webhooks/github` | GitHub PR webhook receiver with `X-Hub-Signature-256` HMAC verification & `X-GitHub-Delivery` idempotency |
| `GET` | `/api/analytics/overview` | Executive KPIs, `dim_repos` health summary, bug hotspots, ML metrics, and eval gate status |

<img src="docs/assets/sentinel-divider.svg" alt="divider" width="100%" />

## 🛠️ Run Locally in VS Code (Windows / Mac / Linux)

Zero external databases or API keys are required — Sentinel boots with SQLite, seeded demo repos, and a trained ML model out of the box.

### 1. Start the FastAPI Backend (Terminal 1)
```powershell
git clone https://github.com/PranavRoy07/Sentinel
cd Sentinel
python -m venv .venv
.venv\Scripts\Activate.ps1        # macOS/Linux: source .venv/bin/activate
pip install -r services/api/requirements.txt
python ml/train.py
cd services/api
uvicorn app.main:app --reload --port 8000
```

### 2. Start the Next.js Dashboard (Terminal 2)
```powershell
cd apps/web
npm install
npm run dev
```
Open **`http://localhost:3000`** (or double-click `demo/index.html` for an instant zero-install preview).

### 3. Run All Automated Tests, Eval Gate & Analytics (Terminal 3)
```powershell
python -m unittest discover -s services/api/tests -v
python evals/run_evals.py
python analytics/run_analytics.py
```

---

<details>
<summary><b>📂 Monorepo Directory Structure</b></summary>

```text
Sentinel/
├─ apps/web/                 # Next.js 14 App Router + TypeScript + Tailwind (5 themes, 4 font pairings)
│  └─ src/
│     ├─ app/                # layout.tsx, globals.css, page.tsx (5 interactive dashboard tabs)
│     ├─ components/         # ThemeControls.tsx, ShapChart.tsx
│     └─ lib/                # Typed FastAPI client with graceful offline demo fallback
├─ services/api/             # FastAPI backend (Python 3.11)
│  ├─ app/                   # main.py, webhook.py, parser.py, risk_model.py, agent.py, sandbox.py, db.py, seed.py
│  └─ tests/                 # test_api.py (HMAC, replay, AST mutation) & test_contracts.py (OpenAPI)
├─ ml/                       # Chronological JIT defect model trainer (train.py), artifacts/, MODEL_CARD.md
├─ analytics/                # dbt project (staging -> marts + schema.yml tests) & run_analytics.py
├─ evals/                    # golden_prs.json, run_evals.py (CI gate), k6_webhook_load.js
├─ docs/                     # ADR-001.md, ANALYTICS_WRITEUP.md, animated SVGs & screenshots in assets/
├─ infra/                    # render.yaml, fly.toml, k8s/deployment.yaml
├─ demo/index.html           # Zero-install standalone HTML preview
├─ docker-compose.yml        # Full-stack local container orchestration
└─ .github/workflows/        # ci.yml, eval.yml, deploy.yml (Trivy v0.36.0)
```

</details>

<details>
<summary><b>⚙️ Environment Variables & Cloud Deployment Reference</b></summary>

| Variable | Where | Default | Description |
| :--- | :--- | :--- | :--- |
| `SENTINEL_ENV` | Render / API | `local` | Runtime environment label (`production` on Render) |
| `GITHUB_WEBHOOK_SECRET` | Render / API | `sentinel_dev_secret` | Shared secret used to verify `X-Hub-Signature-256` HMAC headers |
| `SENTINEL_DB_PATH` | Render / API | `services/api/data/sentinel.db` | Path to SQLite database file |
| `NEXT_PUBLIC_API_URL` | Vercel / Web | `http://localhost:8000` | Public FastAPI URL (set as **Config** variable on Vercel, no trailing `/`) |

</details>

<details>
<summary><b>✅ 8-Phase Capstone Roadmap Completion Matrix</b></summary>

| Phase | Scope | Status |
| :--- | :--- | :---: |
| **Phase 0** | Monorepo scaffold, `ADR-001.md`, `Makefile`, `docker-compose.yml`, pre-commit hooks | ✅ Complete |
| **Phase 1** | FastAPI `/webhooks/github` (HMAC-SHA256 + idempotency), unified diff parser, Semgrep rules, relational schema | ✅ Complete |
| **Phase 2** | Chronological JIT defect ML model (`0.8056` ROC-AUC), SHAP risk drivers, `MODEL_CARD.md` | ✅ Complete |
| **Phase 3** | 5-step AI test agent, 2-tier model router, diff-hash cache, isolated **Python AST mutation sandbox** | ✅ Complete |
| **Phase 4** | Next.js 14 + TypeScript + Tailwind dashboard, 5 themes, 4 font pairings, seeded demo mode, Live Analyzer | ✅ Complete |
| **Phase 5** | Backend unit/integration/contract tests, golden eval suite + CI gate, k6 webhook load test | ✅ Complete |
| **Phase 6** | `dbt` staging/mart SQL models (`fct_pull_requests`, `dim_repos`), Prometheus `/metrics`, analytics write-up | ✅ Complete |
| **Phase 7** | GitHub Actions (`ci.yml`, `eval.yml`, `deploy.yml` with Trivy `v0.36.0`), Render + Vercel live deployment | ✅ Complete |

</details>

<br />

<div align="center">

<img src="docs/assets/sentinel-footer.svg" alt="Sentinel Footer" width="100%" />

</div>
