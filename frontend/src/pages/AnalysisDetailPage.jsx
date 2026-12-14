import React, { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ArrowLeft, Download, FileCode2 } from "lucide-react";
import api, { extractErrorMessage } from "../api/client";
import { AtsScoreExplainer } from "../components/analysis/AtsScoreExplainer";
import { CareerRoadmapPanel } from "../components/analysis/CareerRoadmapPanel";
import { RecommendationsPanel } from "../components/analysis/RecommendationsPanel";
import { RoleRecommendationsPanel } from "../components/analysis/RoleRecommendationsPanel";
import { Button } from "../components/ui/Button";
import { ErrorState } from "../components/ui/ErrorState";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { useToast } from "../context/ToastContext";

export function AnalysisDetailPage() {
  const { id } = useParams();
  const toast = useToast();
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchDetail = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const { data } = await api.get(`/analyses/${id}`);
      setAnalysis(data);
    } catch (err) {
      setError(extractErrorMessage(err, "Unable to load analysis report."));
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    fetchDetail();
  }, [fetchDetail]);

  const handleDownload = async (format) => {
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
      toast.error(extractErrorMessage(err, "Failed to download report."));
    }
  };

  if (loading) return <LoadingSpinner label="Loading full analysis report..." fullHeight />;
  if (error) return <ErrorState message={error} onRetry={fetchDetail} />;

  return (
    <div className="space-y-6 animate-fade-up">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <Link
            to="/history"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500 hover:text-slate-900 mb-2"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            Back to History
          </Link>
          <h1 className="text-2xl font-bold text-slate-900">
            {analysis.job_title} {analysis.company ? `• ${analysis.company}` : ""}
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Resume: <span className="font-medium text-slate-700">{analysis.resume_filename}</span>{" "}
            • Analyzed on {new Date(analysis.created_at).toLocaleString()}
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Button variant="secondary" size="sm" onClick={() => handleDownload("pdf")}>
            <Download className="h-3.5 w-3.5" />
            Export PDF
          </Button>
          <Button variant="secondary" size="sm" onClick={() => handleDownload("json")}>
            <FileCode2 className="h-3.5 w-3.5" />
            Export JSON
          </Button>
        </div>
      </div>

      <AtsScoreExplainer analysis={analysis} />
      <RecommendationsPanel items={analysis.resume_improvements} />
      <RoleRecommendationsPanel roles={analysis.job_role_recommendations} />
      <CareerRoadmapPanel items={analysis.career_roadmap} />
    </div>
  );
}
