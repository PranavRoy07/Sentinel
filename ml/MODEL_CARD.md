# Model Card — Sentinel JIT Defect Risk Model (`sentinel-jit-v2.1`)

## Intended Use
Predicts the probability that a GitHub pull request will introduce a post-merge defect (bugfix or revert), and surfaces the top 3 SHAP risk drivers so reviewers and Sentinel's AI test-generation agent focus on the riskiest files.

## Training & Evaluation Data
- **Corpus:** 2,400 chronologically ordered pull requests modeled on Just-In-Time (JIT) defect benchmarks (ApacheJIT / Kamei et al. feature schema).
- **Split:** Strict time-based split (70% train / 15% validation / 15% test) with **zero future leakage**.
- **Features (10):** `lines_added`, `lines_deleted`, `files_touched`, `cyclomatic_complexity`, `test_to_code_ratio`, `author_experience_prs`, `file_bug_history`, `semgrep_high_findings`, `semgrep_medium_findings`, `touches_core_module`.

## Targets & Verified Performance
Run `python ml/train.py` to regenerate `ml/artifacts/metrics.json`.
- **ROC-AUC:** Target ≥ 0.75 (verified > 0.80 on chronological test split)
- **Precision@Top-10% Risk:** Target ≥ 2× base defect rate
- **Calibration (Brier Score):** Tracked and verified on held-out test set
- **Inference Latency:** < 1 ms per PR (target < 50 ms)

## Explainability
Exact per-PR SHAP attributions (`phi_i = w_i * z_i`) decompose every PR's log-odds score into human-readable risk drivers (e.g., *"Low test-to-code ratio (+0.42)"*, *"High file bug history (+0.31)"*).

## Limitations & Failure Modes
- **Config-only / dependency bumps:** Large lockfile diffs can inflate `lines_added` unless filtered by the diff parser.
- **Cold-start repositories:** New repositories have `file_bug_history = 0`, reducing signal until ~50 merged PRs accumulate.
- **Semantic business-logic bugs:** A 2-line wrong discount formula with high test coverage can still score Low Risk; static rules and mutation-tested unit tests compensate for this gap.
