import React, { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Award,
  BarChart3,
  FileText,
  Sparkles,
  TrendingUp,
  Upload,
} from "lucide-react";
import api, { extractErrorMessage } from "../api/client";
import { RecommendationsPanel } from "../components/analysis/RecommendationsPanel";
import { RoleRecommendationsPanel } from "../components/analysis/RoleRecommendationsPanel";
import { SkillsCategoryGrid } from "../components/analysis/SkillsCategoryGrid";
import { ScoreTrendChart } from "../components/charts/ScoreTrendChart";
import { SkillCoverageChart } from "../components/charts/SkillCoverageChart";
import { Badge } from "../components/ui/Badge";
import { Card, CardHeader } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { ErrorState } from "../components/ui/ErrorState";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { useAuth } from "../context/AuthContext";

function StatCard({ icon: Icon, label, value, hint, accent = "indigo" }) {
  const accentStyles = {
    indigo: "bg-indigo-50 text-indigo-600 border-indigo-100",
    emerald: "bg-emerald-50 text-emerald-600 border-emerald-100",
    amber: "bg-amber-50 text-amber-600 border-amber-100",
    slate: "bg-slate-100 text-slate-700 border-slate-200",
  };

  return (
    <Card padding="p-5">
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
          {label}
        </span>
        <div className={`h-8 w-8 rounded-xl border flex items-center justify-center ${accentStyles[accent]}`}>
          <Icon className="h-4 w-4" />
        </div>
      </div>
      <p className="text-2xl font-extrabold text-slate-900 mt-3">{value}</p>
      {hint && <p className="text-xs text-slate-500 mt-1">{hint}</p>}
    </Card>
  );
}

export function DashboardPage() {
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchDashboard = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const res = await api.get("/dashboard");
      setData(res.data);
    } catch (err) {
      setError(extractErrorMessage(err, "Failed to load dashboard analytics."));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDashboard();
  }, [fetchDashboard]);

  if (loading) return <LoadingSpinner label="Loading your career dashboard..." fullHeight />;
  if (error) return <ErrorState message={error} onRetry={fetchDashboard} />;

  const totalSkillsCount = Object.values(data.detected_skills || {}).reduce(
    (sum, arr) => sum + arr.length,
    0
  );

  return (
    <div className="space-y-7 animate-fade-up">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Welcome back, {user?.full_name?.split(" ")[0] || "there"}
          </h1>
          <p className="text-sm text-slate-500 mt-1">
            Overview of your parsed resumes, estimated ATS compatibility scores, and career readiness.
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5">
          <Link
            to="/resumes"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl border border-slate-200 bg-white text-sm font-medium text-slate-700 hover:bg-slate-50 shadow-subtle"
          >
            <Upload className="h-4 w-4" />
            Upload Resume
          </Link>
          <Link
            to="/analyze"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-900 text-white text-sm font-medium hover:bg-slate-800 shadow-subtle"
          >
            <Sparkles className="h-4 w-4" />
            Run ATS Analysis
          </Link>
        </div>
      </div>

      {/* KPI Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <StatCard
          icon={FileText}
          label="Resumes Uploaded"
          value={data.total_resumes}
          hint={`${data.total_analyses} total analyses run`}
          accent="slate"
        />
        <StatCard
          icon={BarChart3}
          label="Avg Compatibility"
          value={`${data.average_score.toFixed(1)}%`}
          hint="Estimated NLP alignment"
          accent="indigo"
        />
        <StatCard
          icon={TrendingUp}
          label="Highest Match Score"
          value={`${data.highest_score.toFixed(1)}%`}
          hint="Best target job alignment"
          accent="emerald"
        />
        <StatCard
          icon={Award}
          label="Detected Skills"
          value={totalSkillsCount}
          hint="Across 6 skill categories"
          accent="amber"
        />
      </div>

      {/* Empty Onboarding Callout */}
      {data.total_resumes === 0 && (
        <EmptyState
          icon={Upload}
          title="Get started in under 60 seconds"
          description="Upload your PDF or DOCX resume first. Our NLP engine will extract your skills and sections automatically, then match them against any job description."
          action={
            <Link
              to="/resumes"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 shadow-subtle"
            >
              Upload Your First Resume
              <ArrowRight className="h-4 w-4" />
            </Link>
          }
        />
      )}

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader
            title="Compatibility Score Trend"
            subtitle="Estimated compatibility progression across your recent analyses"
          />
          <ScoreTrendChart data={data.score_trend} />
        </Card>

        <Card>
          <CardHeader
            title="Skill Distribution by Category"
            subtitle="Breadth of technical and soft skills extracted from your resumes"
          />
          <SkillCoverageChart detectedSkills={data.detected_skills} />
        </Card>
      </div>

      {/* Detected Skills + Top Missing Skills */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <Card className="lg:col-span-8">
          <CardHeader
            title="Detected Skills Inventory"
            subtitle="Consolidated technical and soft skills extracted from your uploaded resumes"
          />
          <SkillsCategoryGrid skillsByCategory={data.detected_skills} />
        </Card>

        <Card className="lg:col-span-4">
          <CardHeader
            title="Frequent Skill Gaps"
            subtitle="Most common missing skills across your job analyses"
          />
          {data.top_missing_skills?.length ? (
            <div className="space-y-2.5">
              {data.top_missing_skills.map((item) => (
                <div
                  key={item.skill}
                  className="flex items-center justify-between p-2.5 rounded-xl bg-slate-50 border border-slate-200/70"
                >
                  <span className="text-sm font-medium text-slate-800">{item.skill}</span>
                  <Badge tone="danger">Missed {item.count}x</Badge>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-slate-500">
              No recurring skill gaps flagged yet. Run analyses against target roles to spot patterns.
            </p>
          )}
        </Card>
      </div>

      {/* Recent Analyses Table */}
      <Card>
        <CardHeader
          title="Recent Analysis History"
          subtitle="Click any analysis to inspect detailed breakdowns and recommendations"
          action={
            <Link
              to="/history"
              className="text-xs font-semibold text-indigo-600 hover:text-indigo-700 inline-flex items-center gap-1"
            >
              View all <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          }
        />
        {data.recent_analyses?.length ? (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-slate-200 text-xs font-semibold text-slate-500 uppercase tracking-wider">
                  <th className="py-3 pr-4">Target Role</th>
                  <th className="py-3 px-4">Resume</th>
                  <th className="py-3 px-4">Est. Score</th>
                  <th className="py-3 px-4">Skills</th>
                  <th className="py-3 pl-4 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-sm">
                {data.recent_analyses.map((a) => (
                  <tr key={a.id} className="hover:bg-slate-50/70 transition-colors">
                    <td className="py-3.5 pr-4">
                      <p className="font-semibold text-slate-900">{a.job_title}</p>
                      {a.company && <p className="text-xs text-slate-500">{a.company}</p>}
                    </td>
                    <td className="py-3.5 px-4 text-slate-600">{a.resume_filename}</td>
                    <td className="py-3.5 px-4">
                      <Badge
                        tone={
                          a.overall_score >= 75
                            ? "success"
                            : a.overall_score >= 50
                            ? "brand"
                            : "warning"
                        }
                      >
                        {a.overall_score.toFixed(1)}%
                      </Badge>
                    </td>
                    <td className="py-3.5 px-4 text-xs text-slate-600">
                      {a.matched_skills_count} matched / {a.missing_skills_count} missing
                    </td>
                    <td className="py-3.5 pl-4 text-right">
                      <Link
                        to={`/history/${a.id}`}
                        className="text-xs font-semibold text-indigo-600 hover:text-indigo-800"
                      >
                        Inspect Report →
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-sm text-slate-500">No resume analyses have been run yet.</p>
        )}
      </Card>

      {/* Recommended Roles & Improvements */}
      {data.recommended_roles?.length > 0 && (
        <RoleRecommendationsPanel roles={data.recommended_roles} />
      )}
      {data.top_improvements?.length > 0 && (
        <RecommendationsPanel items={data.top_improvements} />
      )}
    </div>
  );
}
