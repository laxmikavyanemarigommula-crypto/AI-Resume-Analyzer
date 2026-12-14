import React from "react";
import { AlertTriangle, RefreshCw } from "lucide-react";
import { Button } from "./Button";

export function ErrorState({ title = "Unable to load data", message, onRetry }) {
  return (
    <div className="flex flex-col items-center justify-center text-center py-12 px-6 border border-rose-200 rounded-2xl bg-rose-50/40">
      <div className="h-11 w-11 rounded-2xl bg-rose-100 flex items-center justify-center mb-3">
        <AlertTriangle className="h-5 w-5 text-rose-600" />
      </div>
      <h4 className="text-base font-semibold text-slate-900">{title}</h4>
      {message && <p className="text-sm text-slate-600 mt-1 max-w-md">{message}</p>}
      {onRetry && (
        <Button variant="secondary" size="sm" className="mt-4" onClick={onRetry}>
          <RefreshCw className="h-3.5 w-3.5" />
          Retry
        </Button>
      )}
    </div>
  );
}
