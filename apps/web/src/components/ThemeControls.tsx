"use client";

import { useEffect, useState } from "react";
import { Palette, Type } from "lucide-react";

const THEMES = [
  { id: "obsidian", label: "Obsidian Cyber", swatch: "#5b8cff" },
  { id: "emerald", label: "Emerald Terminal", swatch: "#10b981" },
  { id: "daylight", label: "Daylight Editorial", swatch: "#2563eb" },
  { id: "solarized", label: "Solarized Slate", swatch: "#f59e0b" },
  { id: "aurora", label: "Violet Aurora", swatch: "#a855f7" },
];

const FONTS = [
  { id: "modern", label: "Inter + JetBrains" },
  { id: "tech", label: "Space Grotesk + Fira" },
  { id: "executive", label: "Plus Jakarta + IBM" },
  { id: "editorial", label: "Fraunces + Source" },
];

export function ThemeControls() {
  const [theme, setTheme] = useState("obsidian");
  const [font, setFont] = useState("modern");

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    document.documentElement.setAttribute("data-font", font);
  }, [theme, font]);

  return (
    <div className="flex flex-wrap items-center gap-2">
      <div className="flex items-center gap-1.5 rounded-xl border border-borderc bg-panel2 px-2.5 py-1.5 text-xs">
        <Palette className="h-3.5 w-3.5 text-accent" />
        <select
          aria-label="Theme selector"
          value={theme}
          onChange={(e) => setTheme(e.target.value)}
          className="bg-transparent text-fg outline-none cursor-pointer"
        >
          {THEMES.map((t) => (
            <option key={t.id} value={t.id} className="bg-panel text-fg">
              {t.label}
            </option>
          ))}
        </select>
      </div>
      <div className="flex items-center gap-1.5 rounded-xl border border-borderc bg-panel2 px-2.5 py-1.5 text-xs">
        <Type className="h-3.5 w-3.5 text-accent2" />
        <select
          aria-label="Font pairing selector"
          value={font}
          onChange={(e) => setFont(e.target.value)}
          className="bg-transparent text-fg outline-none cursor-pointer"
        >
          {FONTS.map((f) => (
            <option key={f.id} value={f.id} className="bg-panel text-fg">
              {f.label}
            </option>
          ))}
        </select>
      </div>
    </div>
  );
}
