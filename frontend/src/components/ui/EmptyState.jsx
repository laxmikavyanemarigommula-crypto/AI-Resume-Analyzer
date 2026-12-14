import React from "react";

export function EmptyState({ icon: Icon, title, description, action }) {
  return (
    <div className="flex flex-col items-center justify-center text-center py-12 px-6 border border-dashed border-slate-200 rounded-2xl bg-slate-50/60">
      {Icon && (
        <div className="h-12 w-12 rounded-2xl bg-white border border-slate-200 shadow-subtle flex items-center justify-center mb-4">
          <Icon className="h-6 w-6 text-slate-500" />
        </div>
      )}
      <h4 className="text-base font-semibold text-slate-900">{title}</h4>
      <p className="text-sm text-slate-500 mt-1.5 max-w-md">{description}</p>
      {action && <div className="mt-5">{action}</div>}
    </div>
  );
}
