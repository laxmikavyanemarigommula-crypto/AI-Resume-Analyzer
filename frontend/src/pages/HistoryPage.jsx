import React, { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Download,
  GitCompareArrows,
  History,
  Trash2,
} from "lucide-react";
import api, { extractErrorMessage } from "../api/client";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card, CardHeader } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { ErrorState } from "../components/ui/ErrorState";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { Modal } from "../components/ui/Modal";
import { useToast } from "../context/ToastContext";

export function HistoryPage() {
  const toast = useToast();
  const [analyses, setAnalyses] = useState([]);
  const [selectedIds, setSelectedIds] = useState([]);
  const [comparison, setComparison] = useState(null);
  const [comparing, setComparing] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchHistory = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const { data } = await api.get("/analyses");
      setAnalyses(data);
    } catch (err) {
      setError(extractErrorMessage(err, "Unable to fetch analysis history."));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchHistory();
  }, [fetchHistory]);

  const toggleSelect = (id) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const handleCompare = async () => {
    if (selectedIds.length < 2) {
      toast.info("Select at least 2 analyses to compare side-by-side.");
      return;
    }
    setComparing(true);
    try {
      const { data } = await api.get(`/analyses/compare?ids=${selectedIds.join(",")}`);
      setComparison(data);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Could not compare selected analyses."));
    } finally {
      setComparing(false);
    }
  };

  const handleDownload = async (id, format = "pdf") => {
    try {
      const response = await api.get(`/analyses/${id}/report?format=${format}`, {
        responseType: "blob",
      });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", `resume_analysis_${id}.${format}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Failed to download analysis report."));
    }
  };

  const handleDelete = async (id) => {
    try {
      await api.delete(`/analyses/${id}`);
      setAnalyses((prev) => prev.filter((a) => a.id !== id));
      setSelectedIds((prev) => prev.filter((item) => item !== id));
      toast.success("Analysis record deleted.");
    } catch (err) {
      toast.error(extractErrorMessage(err, "Failed to delete analysis record."));
    }
  };

  if (loading) return <LoadingSpinner label="Loading analysis history..." fullHeight />;
  if (error) return <ErrorState message={error} onRetry={fetchHistory} />;

  return (
    <div className="space-y-6 animate-fade-up">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Analysis History &amp; Comparison</h1>
          <p className="text-sm text-slate-500 mt-1">
            Review past compatibility evaluations, compare resume iterations, and export reports.
          </p>
        </div>

        <Button
          variant="primary"
          size="md"
          disabled={selectedIds.length < 2}
          loading={comparing}
          onClick={handleCompare}
        >
          <GitCompareArrows className="h-4 w-4" />
          Compare Selected ({selectedIds.length})
        </Button>
      </div>

      {analyses.length === 0 ? (
        <EmptyState
          icon={History}
          title="No analyses recorded yet"
          description="Run your first resume-to-job compatibility analysis to track scores, compare versions, and export PDF reports."
          action={
            <Link
              to="/analyze"
              className="px-4 py-2 rounded-xl bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700"
            >
              Run New Analysis
            </Link>
          }
        />
      ) : (
        <Card>
          <CardHeader
            title={`Saved Analyses (${analyses.length})`}
            subtitle="Check 2 or more rows to compare score progression and skill changes"
          />
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-slate-200 text-xs font-semibold text-slate-500 uppercase tracking-wider">
                  <th className="py-3 pr-3 w-8">Compare</th>
                  <th className="py-3 px-3">Target Role</th>
                  <th className="py-3 px-3">Resume</th>
                  <th className="py-3 px-3">Overall</th>
                  <th className="py-3 px-3">Skills / Semantic</th>
                  <th className="py-3 px-3">Date</th>
                  <th className="py-3 pl-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-sm">
                {analyses.map((a) => (
                  <tr key={a.id} className="hover:bg-slate-50/70 transition-colors">
                    <td className="py-3.5 pr-3">
                      <input
                        type="checkbox"
                        checked={selectedIds.includes(a.id)}
                        onChange={() => toggleSelect(a.id)}
                        className="rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
                        aria-label={`Select analysis ${a.id} for comparison`}
                      />
                    </td>
                    <td className="py-3.5 px-3">
                      <Link
                        to={`/history/${a.id}`}
                        className="font-semibold text-slate-900 hover:text-indigo-600"
                      >
                        {a.job_title}
                      </Link>
                      {a.company && <p className="text-xs text-slate-500">{a.company}</p>}
                    </td>
                    <td className="py-3.5 px-3 text-slate-600">{a.resume_filename}</td>
                    <td className="py-3.5 px-3">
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
                    <td className="py-3.5 px-3 text-xs text-slate-600">
                      {a.skills_score.toFixed(0)}% / {a.semantic_score.toFixed(0)}%
                    </td>
                    <td className="py-3.5 px-3 text-xs text-slate-500">
                      {new Date(a.created_at).toLocaleDateString()}
                    </td>
                    <td className="py-3.5 pl-3">
                      <div className="flex items-center justify-end gap-1.5">
                        <Link
                          to={`/history/${a.id}`}
                          className="px-2.5 py-1 rounded-lg text-xs font-medium text-indigo-600 hover:bg-indigo-50"
                        >
                          View
                        </Link>
                        <button
                          type="button"
                          onClick={() => handleDownload(a.id, "pdf")}
                          className="p-1.5 rounded-lg text-slate-500 hover:text-slate-900 hover:bg-slate-100"
                          title="Download PDF Report"
                        >
                          <Download className="h-4 w-4" />
                        </button>
                        <button
                          type="button"
                          onClick={() => handleDelete(a.id)}
                          className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50"
                          title="Delete Analysis"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      {/* Comparison Modal */}
      <Modal
        open={Boolean(comparison)}
        onClose={() => setComparison(null)}
        title="Side-by-Side Analysis Comparison"
        maxWidth="max-w-4xl"
      >
        {comparison && (
          <div className="space-y-5">
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
                <p className="text-xs text-slate-500 font-medium">Score Progression Delta</p>
                <p
                  className={`text-2xl font-bold mt-1 ${
                    comparison.score_delta >= 0 ? "text-emerald-600" : "text-rose-600"
                  }`}
                >
                  {comparison.score_delta >= 0 ? "+" : ""}
                  {comparison.score_delta}%
                </p>
              </div>
              <div className="p-4 rounded-xl bg-emerald-50/60 border border-emerald-200/70">
                <p className="text-xs text-emerald-700 font-medium">Newly Matched Skills</p>
                <p className="text-xs text-slate-700 mt-1.5">
                  {comparison.newly_matched_skills.length
                    ? comparison.newly_matched_skills.join(", ")
                    : "No new skills gained between runs"}
                </p>
              </div>
              <div className="p-4 rounded-xl bg-amber-50/60 border border-amber-200/70">
                <p className="text-xs text-amber-800 font-medium">Persistent Missing Skills</p>
                <p className="text-xs text-slate-700 mt-1.5">
                  {comparison.persistent_missing_skills.length
                    ? comparison.persistent_missing_skills.join(", ")
                    : "None across all compared runs"}
                </p>
              </div>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm border-collapse">
                <thead>
                  <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                    <th className="py-2 pr-4">Metric</th>
                    {comparison.analyses.map((item) => (
                      <th key={item.id} className="py-2 px-3">
                        #{item.id} • {item.job_title}
                        <span className="block text-[11px] font-normal text-slate-400">
                          {item.resume_filename}
                        </span>
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {[
                    ["Overall Score", "overall_score"],
                    ["Skills Match", "skills_score"],
                    ["Semantic Similarity", "semantic_score"],
                    ["Keyword Coverage", "keyword_score"],
                    ["Experience Relevance", "experience_score"],
                    ["Education Relevance", "education_score"],
                  ].map(([label, key]) => (
                    <tr key={key}>
                      <td className="py-2.5 pr-4 font-medium text-slate-700">{label}</td>
                      {comparison.analyses.map((item) => (
                        <td key={item.id} className="py-2.5 px-3 font-semibold text-slate-900">
                          {Number(item[key]).toFixed(1)}%
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}
