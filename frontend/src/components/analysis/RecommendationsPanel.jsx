import React from "react";
import { Sparkles } from "lucide-react";
import { Badge } from "../ui/Badge";
import { Card, CardHeader } from "../ui/Card";

const PRIORITY_TONE = {
  high: "danger",
  medium: "warning",
  low: "neutral",
};

export function RecommendationsPanel({ items = [] }) {
  return (
    <Card>
      <CardHeader
        title="AI Resume Improvement Recommendations"
        subtitle="Actionable, truthful edits tailored to your resume without fabricating experience"
      />
      {items.length === 0 ? (
        <p className="text-sm text-slate-500">No improvement recommendations available yet.</p>
      ) : (
        <div className="space-y-3">
          {items.map((rec, idx) => (
            <div
              key={rec.id || idx}
              className="p-4 rounded-xl border border-slate-200/80 bg-slate-50/50 hover:bg-white transition-colors"
            >
              <div className="flex flex-wrap items-center justify-between gap-2 mb-1.5">
                <div className="flex items-center gap-2">
                  <Sparkles className="h-4 w-4 text-indigo-600 shrink-0" />
                  <span className="text-xs font-semibold uppercase tracking-wider text-indigo-700">
                    {rec.category}
                  </span>
                </div>
                <Badge tone={PRIORITY_TONE[rec.priority] || "neutral"}>
                  {rec.priority} priority
                </Badge>
              </div>
              <h4 className="text-sm font-semibold text-slate-900">{rec.title}</h4>
              <p className="text-sm text-slate-600 mt-1 leading-relaxed">{rec.description}</p>
            </div>
          ))}
        </div>
      )}
    </Card>
  );
}
