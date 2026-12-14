import React from "react";
import { AlertCircle, CheckCircle2, Info, XCircle } from "lucide-react";
import { Badge } from "../ui/Badge";
import { Card, CardHeader } from "../ui/Card";
import { ScoreRing } from "../ui/ScoreRing";
import { ScoreBreakdownChart } from "../charts/ScoreBreakdownChart";

export function AtsScoreExplainer({ analysis }) {
  if (!analysis) return null;

  return (
    <div className="space-y-6">
      {/* Top Compatibility Summary */}
      <Card>
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
          <div className="lg:col-span-4 flex flex-col items-center text-center p-4 rounded-2xl bg-slate-50 border border-slate-200/70">
            <ScoreRing score={analysis.overall_score} size={136} label="Estimated Fit" />
            <h3 className="text-base font-bold text-slate-900 mt-3">{analysis.job_title}</h3>
            {analysis.company && (
              <p className="text-xs font-medium text-slate-500 mt-0.5">{analysis.company}</p>
            )}
            <Badge tone="brand" className="mt-2.5">
              Engine: {analysis.ai_provider === "claude_api" ? "Local NLP + Claude API" : "Local NLP Engine"}
            </Badge>
          </div>

          <div className="lg:col-span-8">
            <CardHeader
              title="Explainable Compatibility Breakdown"
              subtitle="Weighted multi-factor NLP evaluation across skills, semantics, keywords, experience, and education"
            />
            <ScoreBreakdownChart analysis={analysis} />
          </div>
        </div>

        {/* Transparent Disclaimer */}
        <div className="mt-5 flex items-start gap-3 p-4 rounded-xl bg-indigo-50/60 border border-indigo-200/70">
          <Info className="h-4 w-4 text-indigo-600 shrink-0 mt-0.5" />
          <p className="text-xs text-slate-700 leading-relaxed">{analysis.score_explanation}</p>
        </div>
      </Card>

      {/* Matched vs Missing Skills & Keywords */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card>
          <CardHeader
            title={`Matched Skills (${analysis.matched_skills.length})`}
            subtitle="Skills confirmed in both your resume and the job description"
          />
          {analysis.matched_skills.length ? (
            <div className="flex flex-wrap gap-2">
              {analysis.matched_skills.map((skill) => (
                <Badge key={skill} tone="success">
                  <CheckCircle2 className="h-3 w-3" />
                  {skill}
                </Badge>
              ))}
            </div>
          ) : (
            <p className="text-sm text-slate-500">No direct overlapping skills detected yet.</p>
          )}

          {analysis.matched_keywords.length > 0 && (
            <div className="mt-5 pt-4 border-t border-slate-100">
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2">
                Matched JD Keywords
              </p>
              <div className="flex flex-wrap gap-1.5">
                {analysis.matched_keywords.map((kw) => (
                  <Badge key={kw} tone="neutral">
                    {kw}
                  </Badge>
                ))}
              </div>
            </div>
          )}
        </Card>

        <Card>
          <CardHeader
            title={`Missing / Unlisted Target Skills (${analysis.missing_skills.length})`}
            subtitle="Target skills from the job posting not found in your resume"
          />
          {analysis.missing_skills.length ? (
            <div className="flex flex-wrap gap-2">
              {analysis.missing_skills.map((skill) => (
                <Badge key={skill} tone="danger">
                  <XCircle className="h-3 w-3" />
                  {skill}
                </Badge>
              ))}
            </div>
          ) : (
            <p className="text-sm text-emerald-700 font-medium">
              Great alignment — all extracted target skills were found in your resume.
            </p>
          )}

          {analysis.missing_keywords.length > 0 && (
            <div className="mt-5 pt-4 border-t border-slate-100">
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2">
                Missing Domain Keywords
              </p>
              <div className="flex flex-wrap gap-1.5">
                {analysis.missing_keywords.slice(0, 12).map((kw) => (
                  <Badge key={kw} tone="warning">
                    {kw}
                  </Badge>
                ))}
              </div>
            </div>
          )}
        </Card>
      </div>

      {/* Areas Requiring Improvement */}
      {analysis.improvement_areas?.length > 0 && (
        <Card>
          <CardHeader
            title="Key Areas Requiring Improvement"
            subtitle="Primary bottlenecks lowering your estimated compatibility score"
          />
          <ul className="space-y-2.5">
            {analysis.improvement_areas.map((area, idx) => (
              <li key={idx} className="flex items-start gap-2.5 text-sm text-slate-700">
                <AlertCircle className="h-4 w-4 text-amber-500 shrink-0 mt-0.5" />
                <span>{area}</span>
              </li>
            ))}
          </ul>
        </Card>
      )}
    </div>
  );
}
