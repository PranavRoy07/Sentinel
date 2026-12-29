from __future__ import annotations

import json
import math
import time
from typing import Any

from app.config import MODEL_ARTIFACT_PATH

FEATURE_LABELS = {
    "lines_added": "Lines Added (Churn)",
    "lines_deleted": "Lines Deleted",
    "files_touched": "Files Touched (Spread)",
    "cyclomatic_complexity": "Cyclomatic Complexity",
    "test_to_code_ratio": "Test-to-Code Ratio",
    "author_experience_prs": "Author Repo Experience",
    "file_bug_history": "File Bug Hotspot History",
    "semgrep_high_findings": "High-Severity Static Findings",
    "semgrep_medium_findings": "Medium-Severity Static Findings",
    "touches_core_module": "Touches Core / Auth / Billing Module",
}

DEFAULT_MODEL: dict[str, Any] = {
    "model_version": "sentinel-jit-v2.1-fallback",
    "features": list(FEATURE_LABELS.keys()),
    "log1p_indices": [0, 1, 2, 5],
    "mean": [4.0, 3.2, 1.4, 9.5, 0.35, 3.0, 1.8, 0.35, 0.8, 0.35],
    "std": [1.1, 1.1, 0.7, 6.0, 0.22, 1.0, 1.3, 0.6, 0.9, 0.48],
    "weights": [0.46, 0.16, 0.30, 0.38, -0.52, -0.32, 0.34, 0.58, 0.22, 0.28],
    "bias": -1.15,
}


class RiskModelService:
    def __init__(self) -> None:
        self._model = self._load_model()

    def _load_model(self) -> dict[str, Any]:
        if MODEL_ARTIFACT_PATH.exists():
            return json.loads(MODEL_ARTIFACT_PATH.read_text(encoding="utf-8"))
        return DEFAULT_MODEL

    @property
    def version(self) -> str:
        return str(self._model.get("model_version", "sentinel-jit-v2.1"))

    def predict(self, feature_map: dict[str, float]) -> dict[str, Any]:
        t0 = time.perf_counter()
        feats = self._model["features"]
        log1p_idx = set(self._model.get("log1p_indices", []))
        means = self._model["mean"]
        stds = self._model["std"]
        weights = self._model["weights"]
        bias = float(self._model["bias"])

        logit = bias
        drivers: list[dict[str, Any]] = []
        for idx, name in enumerate(feats):
            raw_val = float(feature_map.get(name, 0.0))
            transformed = math.log1p(max(0.0, raw_val)) if idx in log1p_idx else raw_val
            z = (transformed - means[idx]) / (stds[idx] if stds[idx] > 1e-8 else 1.0)
            shap_val = weights[idx] * z
            logit += shap_val
            drivers.append({
                "feature": name,
                "label": FEATURE_LABELS.get(name, name),
                "value": round(raw_val, 3),
                "shap_impact": round(shap_val, 4),
                "direction": "increases_risk" if shap_val >= 0 else "reduces_risk",
            })

        prob = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, logit))))
        prob = round(prob, 4)
        tier = "HIGH" if prob >= 0.70 else ("MEDIUM" if prob >= 0.40 else "LOW")
        drivers.sort(key=lambda d: abs(d["shap_impact"]), reverse=True)
        inference_ms = round((time.perf_counter() - t0) * 1000.0, 3)

        return {
            "model_version": self.version,
            "probability": prob,
            "risk_tier": tier,
            "inference_ms": inference_ms,
            "top_drivers": drivers[:5],
        }


risk_model_service = RiskModelService()
