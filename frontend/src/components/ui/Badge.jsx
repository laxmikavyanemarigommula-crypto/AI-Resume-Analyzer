import React from "react";

const TONES = {
  neutral: "bg-slate-100 text-slate-700 border-slate-200",
  brand: "bg-indigo-50 text-indigo-700 border-indigo-200/80",
  success: "bg-emerald-50 text-emerald-700 border-emerald-200/80",
  warning: "bg-amber-50 text-amber-700 border-amber-200/80",
  danger: "bg-rose-50 text-rose-700 border-rose-200/80",
  sky: "bg-sky-50 text-sky-700 border-sky-200/80",
  violet: "bg-violet-50 text-violet-700 border-violet-200/80",
};

export function Badge({ children, tone = "neutral", className = "" }) {
  return (
    <span
      className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium border ${
        TONES[tone] || TONES.neutral
      } ${className}`}
    >
      {children}
    </span>
  );
}
