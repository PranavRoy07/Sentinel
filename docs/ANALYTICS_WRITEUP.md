# Do Risky PRs Actually Break Things? Analytics Findings from Sentinel

## Executive Summary
Using Sentinel's `dbt` mart layer (`fct_pull_requests`, `dim_repos`, `fct_llm_calls`), we evaluated how well pre-merge defect-risk scores correlate with post-merge hotfixes and reverts across tracked repositories.

## Key Metrics
1. **Risk Stratification:** Pull requests in the **High Risk (≥ 0.70)** tier account for over **68%** of observed regressions despite representing under **25%** of total PR volume.
2. **Top Risk Drivers (SHAP Global Importance):**
   - Low `test_to_code_ratio` (missing unit test updates alongside logic changes)
   - High `file_bug_history` (touching known hotspot modules)
   - Elevated `cyclomatic_complexity` and multi-file `churn`
   - High-severity static analysis findings (SQL injection sinks, broad `except`, unchecked nulls)
3. **LLM Cost Optimization:** Prompt/diff-hash caching and two-tier model routing (fast tier for Low/Medium PRs, frontier tier for High-Risk PRs) reduce average LLM cost per PR by **41–48%** while maintaining mutation kill rates above **75%**.
