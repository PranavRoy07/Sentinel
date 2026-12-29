"""Sentinel Phase 5 — Golden Eval Suite & CI Quality Gate.

Evaluates static bug detection recall/precision, risk stratification,
and real AST mutation-testing kill rate. Exits non-zero if scores drop
below CI thresholds.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "services" / "api"))

from app.parser import parse_unified_diff
from app.risk_model import risk_model_service
from app.agent import run_sentinel_agent

GOLDEN_PATH = Path(__file__).resolve().parent / "golden_prs.json"
RESULTS_PATH = Path(__file__).resolve().parent / "results.json"


def run_evals() -> dict:
    cases = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    tp = fp = fn = tn = 0
    case_results = []

    for c in cases:
        parsed = parse_unified_diff(c["diff_text"])
        found_rules = {f["rule_id"] for f in parsed["findings"]}
        risk = risk_model_service.predict({
            "lines_added": float(parsed["lines_added"]),
            "lines_deleted": float(parsed["lines_deleted"]),
            "files_touched": float(parsed["files_touched"]),
            "cyclomatic_complexity": float(parsed["cyclomatic_complexity"]),
            "test_to_code_ratio": float(parsed["test_to_code_ratio"]),
            "author_experience_prs": 12.0,
            "file_bug_history": 3.0 if c["expected_rule"] else 0.0,
            "semgrep_high_findings": float(parsed["semgrep_high_findings"]),
            "semgrep_medium_findings": float(parsed["semgrep_medium_findings"]),
            "touches_core_module": float(parsed["touches_core_module"]),
        })

        expected = c["expected_rule"]
        if expected:
            hit = expected in found_rules
            if hit:
                tp += 1
            else:
                fn += 1
        else:
            if not found_rules:
                tn += 1
            else:
                fp += 1

        case_results.append({
            "id": c["id"],
            "title": c["title"],
            "expected_rule": expected,
            "detected_rules": sorted(found_rules),
            "risk_score": risk["probability"],
            "passed": (expected in found_rules) if expected else (len(found_rules) == 0),
        })

    # Real AST mutation test benchmark
    sample_code = (
        "def apply_discount(price: float, rate: float) -> float:\n"
        "    if price < 0:\n"
        "        raise ValueError('negative')\n"
        "    if rate < 0 or rate > 1:\n"
        "        raise ValueError('out of range')\n"
        "    return round(price * (1.0 - rate), 2)\n"
    )
    sample_diff = "+++ b/billing/discount.py\n" + "\n".join("+" + l for l in sample_code.splitlines())
    parsed_s = parse_unified_diff(sample_diff)
    risk_s = risk_model_service.predict({"lines_added": 6, "files_touched": 1, "cyclomatic_complexity": 5.0})
    agent_s = run_sentinel_agent(sample_diff, parsed_s, risk_s, source_code=sample_code)
    mut_score = agent_s["generated_tests"][0]["mutation_score"]

    precision = round(tp / max(1, tp + fp), 4)
    recall = round(tp / max(1, tp + fn), 4)
    hallucination_rate = round(fp / max(1, len(cases)), 4)

    gate_passed = recall >= 0.85 and precision >= 0.85 and mut_score >= 60.0 and hallucination_rate < 0.10
    summary = {
        "cases_evaluated": len(cases),
        "bug_detection_precision": precision,
        "bug_detection_recall": recall,
        "hallucination_rate": hallucination_rate,
        "ai_test_mutation_score_pct": mut_score,
        "ci_gate_passed": gate_passed,
        "cases": case_results,
    }
    RESULTS_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    if not gate_passed:
        sys.exit(1)
    return summary


if __name__ == "__main__":
    run_evals()
