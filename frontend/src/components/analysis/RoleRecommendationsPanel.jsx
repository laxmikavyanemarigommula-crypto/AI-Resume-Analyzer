import React from "react";
import { Compass } from "lucide-react";
import { Badge } from "../ui/Badge";
import { Card, CardHeader } from "../ui/Card";

export function RoleRecommendationsPanel({ roles = [] }) {
  return (
    <Card>
      <CardHeader
        title="Recommended Job Roles"
        subtitle="Best-fit roles ranked by your extracted technical & soft skills"
      />
      {roles.length === 0 ? (
        <p className="text-sm text-slate-500">
          Upload a resume with technical skills to receive personalized job role matches.
        </p>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {roles.map((role, idx) => {
            const meta = role.metadata_json || {};
            const fit = meta.fit_score ?? 0;
            const matched = meta.matched_skills || [];
            const missing = meta.missing_core_skills || [];

            return (
              <div
                key={role.id || idx}
                className="p-4 rounded-xl border border-slate-200/80 bg-white flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <Compass className="h-4 w-4 text-indigo-600" />
                      <h4 className="text-sm font-bold text-slate-900">{role.title}</h4>
                    </div>
                    <Badge tone={fit >= 60 ? "success" : fit >= 35 ? "brand" : "neutral"}>
                      {Math.round(fit)}% fit
                    </Badge>
                  </div>
                  <p className="text-xs text-slate-600 mt-2 leading-relaxed">{role.description}</p>
                </div>

                <div className="mt-3 pt-3 border-t border-slate-100 space-y-2">
                  {matched.length > 0 && (
                    <div className="flex flex-wrap gap-1">
                      {matched.slice(0, 5).map((s) => (
                        <Badge key={s} tone="success">
                          {s}
                        </Badge>
                      ))}
                    </div>
                  )}
                  {missing.length > 0 && (
                    <p className="text-[11px] text-slate-500">
                      Bridge skills: <span className="font-medium text-slate-700">{missing.join(", ")}</span>
                    </p>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </Card>
  );
}
