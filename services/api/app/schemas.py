from __future__ import annotations

from typing import Any
from pydantic import BaseModel, Field


class ShapDriver(BaseModel):
    feature: str
    label: str
    value: float
    shap_impact: float
    direction: str


class FindingOut(BaseModel):
    rule_id: str
    severity: str
    file_path: str
    line_number: int
    message: str
    remediation: str


class GeneratedTestOut(BaseModel):
    target_file: str
    framework: str
    test_code: str
    passed: bool
    mutants_total: int
    mutants_killed: int
    mutation_score: float
    repair_loops: int
    mutant_details: list[dict[str, Any]] = Field(default_factory=list)


class AnalyzeRequest(BaseModel):
    repo_name: str = Field(default="PranavRoy07/sentinel-demo")
    pr_number: int = Field(default=101, ge=1)
    title: str = Field(default="Refactor checkout discount & tax calculator")
    author: str = Field(default="PranavRoy07")
    branch: str = Field(default="feat/checkout-pricing")
    diff_text: str = Field(..., min_length=5)
    source_code: str | None = Field(
        default=None,
        description="Optional standalone Python module code to run real AST mutation testing against.",
    )
    author_experience_prs: int = Field(default=14, ge=1)
    file_bug_history: int = Field(default=3, ge=0)
    persist: bool = Field(default=True)


class AnalyzeResponse(BaseModel):
    pr_id: int | None
    repo_name: str
    pr_number: int
    title: str
    risk_score: float
    risk_tier: str
    inference_ms: float
    features: dict[str, float]
    top_drivers: list[ShapDriver]
    findings: list[FindingOut]
    generated_tests: list[GeneratedTestOut]
    agent_trace: list[dict[str, Any]]
    llm_model_used: str
    cache_hit: bool
    cost_usd: float
    check_run_conclusion: str
    pr_comment_markdown: str
