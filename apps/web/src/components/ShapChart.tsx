"use client";

import { ShapDriver } from "@/lib/demoData";

export function ShapChart({ drivers }: { drivers: ShapDriver[] }) {
  const maxAbs = Math.max(0.25, ...drivers.map((d) => Math.abs(d.shap_impact)));

  return (
    <div className="space-y-2.5">
      {drivers.map((d) => {
        const pct = Math.min(100, Math.round((Math.abs(d.shap_impact) / maxAbs) * 100));
        const isRisk = d.shap_impact >= 0;
        return (
          <div key={d.feature} className="space-y-1">
            <div className="flex items-center justify-between text-xs">
              <span className="font-medium text-fg">
                {d.label}{" "}
                <span className="font-mono text-muted">({d.value})</span>
              </span>
              <span
                className={`font-mono font-semibold ${
                  isRisk ? "text-rose-400" : "text-emerald-400"
                }`}
              >
                {d.shap_impact >= 0 ? `+${d.shap_impact.toFixed(3)}` : d.shap_impact.toFixed(3)}
              </span>
            </div>
            <div className="h-2 w-full overflow-hidden rounded-full bg-panel2">
              <div
                className={`h-full rounded-full transition-all duration-500 ${
                  isRisk
                    ? "bg-gradient-to-r from-amber-500 to-rose-500"
                    : "bg-gradient-to-r from-teal-400 to-emerald-500"
                }`}
                style={{ width: `${pct}%` }}
              />
            </div>
          </div>
        );
      })}
    </div>
  );
}
