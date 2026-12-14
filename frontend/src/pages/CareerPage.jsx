import React, { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Compass } from "lucide-react";
import api, { extractErrorMessage } from "../api/client";
import { CareerRoadmapPanel } from "../components/analysis/CareerRoadmapPanel";
import { RoleRecommendationsPanel } from "../components/analysis/RoleRecommendationsPanel";
import { EmptyState } from "../components/ui/EmptyState";
import { ErrorState } from "../components/ui/ErrorState";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";

export function CareerPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchCareerData = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const res = await api.get("/dashboard");
      setData(res.data);
    } catch (err) {
      setError(extractErrorMessage(err, "Unable to load career recommendations."));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchCareerData();
  }, [fetchCareerData]);

  if (loading) return <LoadingSpinner label="Building your career recommendations..." fullHeight />;
  if (error) return <ErrorState message={error} onRetry={fetchCareerData} />;

  const hasData = data.recommended_roles?.length || data.career_roadmap?.length;

  return (
    <div className="space-y-6 animate-fade-up">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Career &amp; Role Intelligence</h1>
        <p className="text-sm text-slate-500 mt-1">
          Personalized job role recommendations, skill gap priorities, and your 30/60/90-day growth plan.
        </p>
      </div>

      {!hasData ? (
        <EmptyState
          icon={Compass}
          title="No career recommendations generated yet"
          description="Upload a resume or run an ATS analysis to unlock personalized role matches, certification paths, and a learning roadmap."
          action={
            <Link
              to="/resumes"
              className="px-4 py-2 rounded-xl bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700"
            >
              Upload Resume
            </Link>
          }
        />
      ) : (
        <>
          <RoleRecommendationsPanel roles={data.recommended_roles} />
          <CareerRoadmapPanel items={data.career_roadmap} />
        </>
      )}
    </div>
  );
}
