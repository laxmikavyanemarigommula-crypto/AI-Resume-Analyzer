import React from "react";

export function LoadingSpinner({ label = "Loading...", fullHeight = false }) {
  return (
    <div
      className={`flex flex-col items-center justify-center gap-3 ${
        fullHeight ? "min-h-[60vh]" : "py-12"
      }`}
    >
      <div className="h-8 w-8 rounded-full border-[2.5px] border-slate-200 border-t-indigo-600 animate-spin" />
      <p className="text-sm font-medium text-slate-500">{label}</p>
    </div>
  );
}
