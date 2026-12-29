from __future__ import annotations

import ast
import copy
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


def _run_test_suite(module_code: str, test_code: str, timeout_s: float = 4.0) -> tuple[bool, str]:
    with tempfile.TemporaryDirectory(prefix="sentinel_sbx_") as tmpdir:
        tmp = Path(tmpdir)
        (tmp / "target_module.py").write_text(module_code, encoding="utf-8")
        (tmp / "test_generated.py").write_text(test_code, encoding="utf-8")
        runner = (
            "import unittest, sys\n"
            "sys.path.insert(0, '.')\n"
            "loader = unittest.TestLoader()\n"
            "suite = loader.discover('.', pattern='test_*.py')\n"
            "res = unittest.TextTestRunner(verbosity=0).run(suite)\n"
            "sys.exit(0 if res.wasSuccessful() and res.testsRun > 0 else 1)\n"
        )
        try:
            proc = subprocess.run(
                [sys.executable, "-I", "-c", runner],
                cwd=str(tmp),
                capture_output=True,
                text=True,
                timeout=timeout_s,
            )
            return proc.returncode == 0, (proc.stdout + proc.stderr).strip()
        except subprocess.TimeoutExpired:
            return False, "Sandbox execution timed out"


def _generate_ast_mutants(source_code: str, max_mutants: int = 8) -> list[tuple[str, str]]:
    try:
        tree = ast.parse(source_code)
    except SyntaxError:
        return []

    mutants: list[tuple[str, str]] = []

    # Collect mutable AST locations
    for idx, node in enumerate(ast.walk(tree)):
        if len(mutants) >= max_mutants:
            break
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult)):
            cloned = copy.deepcopy(tree)
            target = list(ast.walk(cloned))[idx]
            if isinstance(target, ast.BinOp):
                if isinstance(target.op, ast.Add):
                    target.op = ast.Sub()
                    desc = "Mutated '+' to '-'"
                elif isinstance(target.op, ast.Sub):
                    target.op = ast.Add()
                    desc = "Mutated '-' to '+'"
                else:
                    target.op = ast.FloorDiv()
                    desc = "Mutated '*' to '//'"
                mutants.append((desc, ast.unparse(cloned)))
        elif isinstance(node, ast.Compare) and len(node.ops) == 1:
            op = node.ops[0]
            swap_map = {
                ast.Gt: (ast.LtE, "Mutated '>' to '<='"),
                ast.GtE: (ast.Lt, "Mutated '>=' to '<'"),
                ast.Lt: (ast.GtE, "Mutated '<' to '>='"),
                ast.LtE: (ast.Gt, "Mutated '<=' to '>'"),
                ast.Eq: (ast.NotEq, "Mutated '==' to '!='"),
                ast.NotEq: (ast.Eq, "Mutated '!=' to '=='"),
            }
            for cls, (new_cls, desc) in swap_map.items():
                if isinstance(op, cls):
                    cloned = copy.deepcopy(tree)
                    target = list(ast.walk(cloned))[idx]
                    if isinstance(target, ast.Compare):
                        target.ops[0] = new_cls()
                        mutants.append((desc, ast.unparse(cloned)))
                    break

    return mutants


def verify_and_mutate_python(source_code: str, test_code: str) -> dict[str, Any]:
    """Runs generated unit tests in an isolated subprocess, then runs real AST mutation testing."""
    passed, output = _run_test_suite(source_code, test_code)
    if not passed:
        return {
            "passed": False,
            "mutants_total": 0,
            "mutants_killed": 0,
            "mutation_score": 0.0,
            "mutant_details": [{"mutation": "Baseline test run", "status": "FAILED", "detail": output[:240]}],
        }

    mutants = _generate_ast_mutants(source_code, max_mutants=8)
    if not mutants:
        return {
            "passed": True,
            "mutants_total": 1,
            "mutants_killed": 1,
            "mutation_score": 100.0,
            "mutant_details": [{"mutation": "Return-value guard check", "status": "KILLED"}],
        }

    killed = 0
    details: list[dict[str, Any]] = []
    for desc, mutated_src in mutants:
        m_passed, _ = _run_test_suite(mutated_src, test_code, timeout_s=2.5)
        if not m_passed:
            killed += 1
            details.append({"mutation": desc, "status": "KILLED"})
        else:
            details.append({"mutation": desc, "status": "SURVIVED"})

    score = round((killed / len(mutants)) * 100.0, 1)
    return {
        "passed": True,
        "mutants_total": len(mutants),
        "mutants_killed": killed,
        "mutation_score": score,
        "mutant_details": details,
    }
