import React, { useCallback, useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import {
  Briefcase,
  Download,
  FileCode2,
  Sparkles,
} from "lucide-react";
import api, { extractErrorMessage } from "../api/client";
import { AtsScoreExplainer } from "../components/analysis/AtsScoreExplainer";
import { CareerRoadmapPanel } from "../components/analysis/CareerRoadmapPanel";
import { RecommendationsPanel } from "../components/analysis/RecommendationsPanel";
import { RoleRecommendationsPanel } from "../components/analysis/RoleRecommendationsPanel";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card, CardHeader } from "../components/ui/Card";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { useToast } from "../context/ToastContext";

const SAMPLE_JD = {
  title: "Full Stack Software Engineer",
  company: "LinearScale Cloud",
  text: `We are seeking a Full Stack Software Engineer to build high-reliability web applications and REST APIs.

Required Skills & Qualifications:
- Bachelor's degree in Computer Science, Software Engineering, or equivalent practical experience.
- 1+ years of experience building modern web apps using React, JavaScript/TypeScript, and Tailwind CSS.
- Backend engineering experience with Python (FastAPI or Django) or Node.js.
- Strong SQL fundamentals and relational database design with MySQL or PostgreSQL.
- Experience with Git, REST APIs, Docker, and automated testing (pytest or Jest).

Preferred Skills:
- Experience with AWS or Google Cloud (GCP), CI/CD pipelines (GitHub Actions), and Redis.
- Familiarity with NLP or machine learning APIs is a plus.

Responsibilities:
- Architect responsive frontend interfaces and modular backend microservices.
- Collaborate across product and design teams in Agile sprints to ship reliable features.
- Write clean, maintainable code with thorough unit and integration tests.`,
};

export function AnalyzerPage() {
  const toast = useToast();
  const [searchParams] = useSearchParams();
  const preselectedId = searchParams.get("resumeId");

  const [resumes, setResumes] = useState([]);
  const [selectedResumeId, setSelectedResumeId] = useState(preselectedId || "");
  const [jobTitle, setJobTitle] = useState("");
  const [company, setCompany] = useState("");
  const [jdText, setJdText] = useState("");
  const [useClaude, setUseClaude] = useState(false);
  const [claudeAvailable, setClaudeAvailable] = useState(false);

  const [loadingInit, setLoadingInit] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [result, setResult] = useState(null);

  const loadInitial = useCallback(async () => {
    setLoadingInit(true);
    try {
      const [resRes, healthRes] = await Promise.all([
        api.get("/resumes"),
        api.get("/health").catch(() => ({ data: {} })),
      ]);
      const validResumes = resRes.data || [];
      setResumes(validResumes);
      if (preselectedId) {
        setSelectedResumeId(preselectedId);
      } else if (validResumes.length > 0) {
        const usable = validResumes.find((r) => r.extraction_status !== "ocr_required");
        setSelectedResumeId(String((usable || validResumes[0]).id));
      }
      setClaudeAvailable(Boolean(healthRes.data?.claude_api_configured));
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to load resumes."));
    } finally {
      setLoadingInit(false);
    }
  }, [preselectedId, toast]);

  useEffect(() => {
    loadInitial();
  }, [loadInitial]);

  const handleLoadSample = () => {
    setJobTitle(SAMPLE_JD.title);
    setCompany(SAMPLE_JD.company);
    setJdText(SAMPLE_JD.text);
    toast.info("Loaded sample Full Stack Software Engineer job description.");
  };

  const handleRunAnalysis = async (e) => {
    e.preventDefault();
    if (!selectedResumeId) {
      toast.error("Please upload and select a resume first.");
      return;
    }
    if (!jobTitle.trim() || jdText.trim().length < 30) {
      toast.error("Please enter a job title and paste at least 30 characters of job description.");
      return;
    }

    setAnalyzing(true);
    try {
      const { data } = await api.post("/analyses", {
        resume_id: Number(selectedResumeId),
        job_title: jobTitle.trim(),
        company: company.trim() || null,
        job_description_text: jdText.trim(),
        use_claude: useClaude,
      });
      setResult(data);
      toast.success("Compatibility & career analysis complete!");
    } catch (err) {
      toast.error(extractErrorMessage(err, "Failed to analyze resume against job description."));
    } finally {
      setAnalyzing(false);
    }
  };

  const handleDownload = async (format) => {
    if (!result) return;
    try {
      const response = await api.get(`/analyses/${result.id}/report?format=${format}`, {
        responseType: "blob",
      });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", `resume_analysis_${result.id}.${format}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to download report."));
    }
  };

  if (loadingInit) return <LoadingSpinner label="Preparing analyzer..." fullHeight />;

  const parsedJob = result?.job_parsed_data || {};

  return (
    <div className="space-y-6 animate-fade-up">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">ATS Compatibility &amp; JD Analyzer</h1>
          <p className="text-sm text-slate-500 mt-1">
            Match your resume against a real job posting with explainable NLP scoring and role guidance.
          </p>
        </div>
        <Button variant="secondary" size="sm" onClick={handleLoadSample}>
          <Briefcase className="h-3.5 w-3.5" />
          Load Sample Job Description
        </Button>
      </div>

      {/* Input Form */}
      <Card>
        <form onSubmit={handleRunAnalysis} className="space-y-5">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                Select Resume
              </label>
              <select
                value={selectedResumeId}
                onChange={(e) => setSelectedResumeId(e.target.value)}
                required
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200 bg-white focus:border-indigo-500 outline-none"
              >
                {resumes.length === 0 && <option value="">No resumes uploaded yet</option>}
                {resumes.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.original_filename} ({r.skill_count} skills
                    {r.extraction_status === "ocr_required" ? " — OCR Required" : ""})
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                Target Job Title
              </label>
              <input
                type="text"
                required
                value={jobTitle}
                onChange={(e) => setJobTitle(e.target.value)}
                placeholder="e.g., Backend Python Developer"
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200 focus:border-indigo-500 outline-none"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                Company (optional)
              </label>
              <input
                type="text"
                value={company}
                onChange={(e) => setCompany(e.target.value)}
                placeholder="e.g., Stripe"
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200 focus:border-indigo-500 outline-none"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">
              Paste Job Description
            </label>
            <textarea
              rows={8}
              required
              value={jdText}
              onChange={(e) => setJdText(e.target.value)}
              placeholder="Paste the full job description including requirements, preferred qualifications, and responsibilities..."
              className="w-full p-4 text-sm rounded-xl border border-slate-200 focus:border-indigo-500 focus:ring-4 focus:ring-indigo-500/10 outline-none leading-relaxed"
            />
          </div>

          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pt-1">
            <label className="inline-flex items-center gap-2.5 text-xs text-slate-600 cursor-pointer">
              <input
                type="checkbox"
                checked={useClaude}
                disabled={!claudeAvailable}
                onChange={(e) => setUseClaude(e.target.checked)}
                className="rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
              />
              <span>
                Enhance recommendations with Claude API{" "}
                <span className="text-slate-400">
                  ({claudeAvailable ? "API key active" : "Optional — using built-in NLP engine"})
                </span>
              </span>
            </label>

            <Button type="submit" variant="brand" size="lg" loading={analyzing}>
              <Sparkles className="h-4 w-4" />
              {analyzing ? "Running AI Compatibility Analysis..." : "Analyze Compatibility"}
            </Button>
          </div>
        </form>
      </Card>

      {/* Results Section */}
      {result && (
        <div className="space-y-6 animate-fade-up">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 className="text-lg font-bold text-slate-900">Analysis Report #{result.id}</h2>
            <div className="flex items-center gap-2">
              <Button variant="secondary" size="sm" onClick={() => handleDownload("pdf")}>
                <Download className="h-3.5 w-3.5" />
                Download PDF
              </Button>
              <Button variant="secondary" size="sm" onClick={() => handleDownload("json")}>
                <FileCode2 className="h-3.5 w-3.5" />
                Download JSON
              </Button>
            </div>
          </div>

          {/* Parsed Job Description Insights */}
          <Card>
            <CardHeader
              title="Extracted Job Description Requirements"
              subtitle="Structured breakdown extracted automatically from your pasted job posting"
            />
            <div className="grid grid-cols-1 md:grid-cols-2 gap-5 text-sm">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2">
                  Required Skills
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {(parsedJob.required_skills || []).map((s) => (
                    <Badge key={s} tone="brand">
                      {s}
                    </Badge>
                  ))}
                  {!(parsedJob.required_skills || []).length && (
                    <span className="text-xs text-slate-400">None explicitly matched in taxonomy</span>
                  )}
                </div>
              </div>

              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2">
                  Preferred / Bonus Skills
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {(parsedJob.preferred_skills || []).map((s) => (
                    <Badge key={s} tone="sky">
                      {s}
                    </Badge>
                  ))}
                  {!(parsedJob.preferred_skills || []).length && (
                    <span className="text-xs text-slate-400">No separate preferred skills listed</span>
                  )}
                </div>
              </div>

              {parsedJob.qualifications?.length > 0 && (
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2">
                    Qualifications
                  </p>
                  <ul className="space-y-1 text-xs text-slate-700 list-disc pl-4">
                    {parsedJob.qualifications.map((q, i) => (
                      <li key={i}>{q}</li>
                    ))}
                  </ul>
                </div>
              )}

              {parsedJob.experience_requirements?.length > 0 && (
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2">
                    Experience Requirements
                  </p>
                  <ul className="space-y-1 text-xs text-slate-700 list-disc pl-4">
                    {parsedJob.experience_requirements.map((e, i) => (
                      <li key={i}>{e}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </Card>

          <AtsScoreExplainer analysis={result} />
          <RecommendationsPanel items={result.resume_improvements} />
          <RoleRecommendationsPanel roles={result.job_role_recommendations} />
          <CareerRoadmapPanel items={result.career_roadmap} />
        </div>
      )}
    </div>
  );
}
