from __future__ import annotations

import re
from typing import Any

SEMGREP_RULES: list[dict[str, Any]] = [
    {
        "rule_id": "sentinel.py.sql-injection",
        "severity": "HIGH",
        "pattern": re.compile(r"""(execute|cursor\.execute)\s*\(\s*f["'].*\{"""),
        "message": "Potential SQL injection via f-string interpolation in SQL query.",
        "remediation": "Use parameterized SQL queries with placeholders (?, %s, or :param).",
    },
    {
        "rule_id": "sentinel.sec.hardcoded-secret",
        "severity": "HIGH",
        "pattern": re.compile(r"""(api_key|secret_key|password|token)\s*=\s*["'][A-Za-z0-9_\-]{8,}["']""", re.I),
        "message": "Hardcoded credential or API token detected in diff.",
        "remediation": "Load secrets from environment variables or a managed secret store.",
    },
    {
        "rule_id": "sentinel.py.unsafe-eval",
        "severity": "HIGH",
        "pattern": re.compile(r"\b(eval|exec)\s*\("),
        "message": "Dynamic code execution via eval()/exec() introduces remote code execution risk.",
        "remediation": "Use ast.literal_eval() or explicit dispatch maps instead of eval/exec.",
    },
    {
        "rule_id": "sentinel.py.subprocess-shell-true",
        "severity": "HIGH",
        "pattern": re.compile(r"subprocess\.(run|Popen|call)\([^)]*shell\s*=\s*True"),
        "message": "subprocess invoked with shell=True exposes command-injection vectors.",
        "remediation": "Pass an argument list with shell=False.",
    },
    {
        "rule_id": "sentinel.py.broad-except",
        "severity": "MEDIUM",
        "pattern": re.compile(r"^\s*except(\s+Exception)?\s*:\s*(pass|\.\.\.)?$"),
        "message": "Overly broad exception handler silently swallows runtime failures.",
        "remediation": "Catch specific exception classes and log or re-raise with context.",
    },
    {
        "rule_id": "sentinel.js.dangerously-set-html",
        "severity": "HIGH",
        "pattern": re.compile(r"dangerouslySetInnerHTML|innerHTML\s*="),
        "message": "Unescaped HTML injection sink may enable Cross-Site Scripting (XSS).",
        "remediation": "Sanitize HTML with DOMPurify or render safe JSX nodes.",
    },
    {
        "rule_id": "sentinel.py.mutable-default-arg",
        "severity": "MEDIUM",
        "pattern": re.compile(r"def\s+\w+\([^)]*=\s*(\[\]|\{\})"),
        "message": "Mutable default argument persists state across function calls.",
        "remediation": "Default to None and initialize inside the function body.",
    },
    {
        "rule_id": "sentinel.py.float-equality",
        "severity": "LOW",
        "pattern": re.compile(r"==\s*\d+\.\d+"),
        "message": "Direct floating-point equality comparison can fail due to IEEE-754 rounding.",
        "remediation": "Use math.isclose() or Decimal for financial/exact calculations.",
    },
]

CORE_PATH_HINTS = ("auth", "billing", "payment", "checkout", "security", "db", "core", "engine", "webhook", "api")
BRANCH_TOKENS = re.compile(r"\b(if|elif|for|while|except|and|or|case|catch|\?)\b")


def detect_language(path: str) -> str:
    lower = path.lower()
    if lower.endswith(".py"):
        return "Python"
    if lower.endswith((".ts", ".tsx")):
        return "TypeScript"
    if lower.endswith((".js", ".jsx")):
        return "JavaScript"
    if lower.endswith(".sql"):
        return "SQL"
    return "Other"


def parse_unified_diff(diff_text: str) -> dict[str, Any]:
    files: list[dict[str, Any]] = []
    findings: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    current_line_no = 1
    functions_touched: list[str] = []

    for raw_line in diff_text.splitlines():
        if raw_line.startswith("+++ b/") or raw_line.startswith("+++ "):
            path = raw_line[6:].strip() if raw_line.startswith("+++ b/") else raw_line[4:].strip()
            if path == "/dev/null":
                continue
            current = {
                "path": path,
                "language": detect_language(path),
                "additions": 0,
                "deletions": 0,
                "branch_count": 0,
                "is_test_file": bool(re.search(r"(^|/)tests?/|test_.*\.py$|\.(test|spec)\.(ts|tsx|js|jsx)$", path)),
                "added_lines": [],
            }
            files.append(current)
            current_line_no = 1
            continue

        if raw_line.startswith("@@"):
            m = re.search(r"\+(\d+)", raw_line)
            if m:
                current_line_no = int(m.group(1))
            continue

        if current is None:
            # Support raw code snippets pasted without unified diff headers
            current = {
                "path": "src/changed_module.py",
                "language": "Python",
                "additions": 0,
                "deletions": 0,
                "branch_count": 0,
                "is_test_file": False,
                "added_lines": [],
            }
            files.append(current)

        if raw_line.startswith("+") and not raw_line.startswith("+++"):
            code_line = raw_line[1:]
            current["additions"] += 1
            current["added_lines"].append((current_line_no, code_line))
            current["branch_count"] += len(BRANCH_TOKENS.findall(code_line))

            fn_match = re.search(r"\bdef\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(|\bfunction\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(", code_line)
            if fn_match:
                fn_name = fn_match.group(1) or fn_match.group(2)
                if fn_name and fn_name not in functions_touched:
                    functions_touched.append(fn_name)

            for rule in SEMGREP_RULES:
                if rule["pattern"].search(code_line):
                    findings.append({
                        "rule_id": rule["rule_id"],
                        "severity": rule["severity"],
                        "file_path": current["path"],
                        "line_number": current_line_no,
                        "message": rule["message"],
                        "remediation": rule["remediation"],
                    })
            current_line_no += 1
        elif raw_line.startswith("-") and not raw_line.startswith("---"):
            current["deletions"] += 1
        elif not raw_line.startswith(("diff ", "index ", "--- ")):
            # Treat non-prefixed lines in raw paste mode as additions
            if not any(line.startswith("+") for line in diff_text.splitlines()):
                current["additions"] += 1
                current["added_lines"].append((current_line_no, raw_line))
                current["branch_count"] += len(BRANCH_TOKENS.findall(raw_line))
                for rule in SEMGREP_RULES:
                    if rule["pattern"].search(raw_line):
                        findings.append({
                            "rule_id": rule["rule_id"],
                            "severity": rule["severity"],
                            "file_path": current["path"],
                            "line_number": current_line_no,
                            "message": rule["message"],
                            "remediation": rule["remediation"],
                        })
            current_line_no += 1

    total_added = sum(f["additions"] for f in files)
    total_deleted = sum(f["deletions"] for f in files)
    test_added = sum(f["additions"] for f in files if f["is_test_file"])
    prod_added = max(1, total_added - test_added)
    test_to_code_ratio = round(min(1.0, test_added / prod_added), 3)

    for f in files:
        f["cyclomatic_complexity"] = round(1.0 + f["branch_count"] * 1.15, 2)

    avg_complexity = (
        round(sum(f["cyclomatic_complexity"] for f in files) / len(files), 2)
        if files
        else 1.0
    )
    touches_core = 1.0 if any(
        any(h in f["path"].lower() for h in CORE_PATH_HINTS) for f in files
    ) else 0.0

    semgrep_high = sum(1 for x in findings if x["severity"] == "HIGH")
    semgrep_medium = sum(1 for x in findings if x["severity"] == "MEDIUM")

    return {
        "files": files,
        "findings": findings,
        "functions_touched": functions_touched,
        "lines_added": total_added,
        "lines_deleted": total_deleted,
        "files_touched": len(files),
        "cyclomatic_complexity": avg_complexity,
        "test_to_code_ratio": test_to_code_ratio,
        "semgrep_high_findings": semgrep_high,
        "semgrep_medium_findings": semgrep_medium,
        "touches_core_module": touches_core,
    }
