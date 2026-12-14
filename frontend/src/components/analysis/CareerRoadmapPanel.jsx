import React from "react";
import { Award, FolderGit2, Milestone, Target } from "lucide-react";
import { Badge } from "../ui/Badge";
import { Card, CardHeader } from "../ui/Card";

function categoryIcon(category = "") {
  const low = category.toLowerCase();
  if (low.includes("skill")) return Target;
  if (low.includes("project")) return FolderGit2;
  if (low.includes("cert")) return Award;
  return Milestone;
}

export function CareerRoadmapPanel({ items = [] }) {
  return (
    <Card>
      <CardHeader
        title="Career Recommendations & Learning Roadmap"
        subtitle="Skill gaps, learning priorities, portfolio projects, certifications, and 30/60/90-day plan"
      />
      {items.length === 0 ? (
        <p className="text-sm text-slate-500">
          Run a resume analysis to generate your personalized career roadmap.
        </p>
      ) : (
        <div className="space-y-4">
          {items.map((item, idx) => {
            const Icon = categoryIcon(item.category);
            const phases = item.metadata_json?.phases || [];
            return (
              <div
                key={item.id || idx}
                className="p-4 rounded-xl border border-slate-200/80 bg-slate-50/50"
              >
                <div className="flex items-center justify-between gap-2 mb-1.5">
                  <div className="flex items-center gap-2">
                    <Icon className="h-4 w-4 text-indigo-600" />
                    <span className="text-xs font-semibold uppercase tracking-wider text-slate-600">
                      {item.category}
                    </span>
                  </div>
                  <Badge tone={item.priority === "high" ? "brand" : "neutral"}>
                    {item.priority}
                  </Badge>
                </div>
                <h4 className="text-sm font-semibold text-slate-900">{item.title}</h4>
                <p className="text-sm text-slate-600 mt-1 leading-relaxed">{item.description}</p>

                {phases.length > 0 && (
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mt-3">
                    {phases.map((p) => (
                      <div
                        key={p.phase}
                        className="p-3 rounded-lg bg-white border border-slate-200/80"
                      >
                        <p className="text-xs font-bold text-indigo-600">{p.phase}</p>
                        <p className="text-xs text-slate-700 mt-1">{p.goal}</p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </Card>
  );
}
