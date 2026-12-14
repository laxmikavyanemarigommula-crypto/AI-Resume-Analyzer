import React from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  BarChart3,
  CheckCircle2,
  Compass,
  FileSearch,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";

const FEATURES = [
  {
    icon: FileSearch,
    title: "Intelligent PDF & DOCX Parsing",
    description:
      "Extracts candidate details, education, projects, internships, certifications, and categorized skills using PyMuPDF, python-docx, and spaCy—with graceful OCR detection for scanned PDFs.",
  },
  {
    icon: BarChart3,
    title: "Explainable Compatibility Scoring",
    description:
      "Transparently breaks down estimated fit across skills match, Sentence Transformer semantic similarity, keyword coverage, experience, and education.",
  },
  {
    icon: Sparkles,
    title: "Non-Fabricating AI Improvements",
    description:
      "Upgrades weak action verbs, identifies missing keywords, and sharpens project & summary bullets strictly from your real experience.",
  },
  {
    icon: Compass,
    title: "Role Matching & Career Roadmap",
    description:
      "Recommends best-fit roles (Full Stack, Python, Java, ML, Data Analyst) and builds a 30/60/90-day learning plan with certifications and projects.",
  },
];

export function LandingPage() {
  const { isAuthenticated } = useAuth();

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      {/* Top Navbar */}
      <header className="sticky top-0 z-30 bg-white/80 backdrop-blur-md border-b border-slate-200/70">
        <div className="max-w-7xl mx-auto px-4 sm:px-8 h-16 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="h-8 w-8 rounded-xl bg-gradient-to-br from-indigo-600 to-violet-600 flex items-center justify-center text-white font-bold text-sm shadow-subtle">
              SL
            </div>
            <span className="font-display font-bold text-slate-900 text-base">SkillLens AI</span>
          </Link>

          <div className="flex items-center gap-3">
            {isAuthenticated ? (
              <Link
                to="/dashboard"
                className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-900 text-white text-sm font-medium hover:bg-slate-800 transition-colors"
              >
                Open Dashboard
                <ArrowRight className="h-4 w-4" />
              </Link>
            ) : (
              <>
                <Link
                  to="/login"
                  className="px-4 py-2 rounded-xl text-sm font-medium text-slate-700 hover:bg-slate-100 transition-colors"
                >
                  Sign in
                </Link>
                <Link
                  to="/register"
                  className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-slate-900 text-white text-sm font-medium hover:bg-slate-800 shadow-subtle transition-colors"
                >
                  Get Started
                  <ArrowRight className="h-4 w-4" />
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden pt-16 pb-20 sm:pt-24 sm:pb-28">
        <div className="absolute inset-x-0 -top-40 -z-10 transform-gpu overflow-hidden blur-3xl">
          <div className="mx-auto h-[360px] w-[720px] rounded-full bg-gradient-to-tr from-indigo-200/70 via-sky-100/60 to-violet-200/70 opacity-70" />
        </div>

        <div className="max-w-5xl mx-auto px-4 sm:px-8 text-center">
          <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-indigo-50 border border-indigo-200/80 text-indigo-700 text-xs font-semibold mb-6">
            <Sparkles className="h-3.5 w-3.5" />
            Explainable NLP + Sentence Transformers + Career Roadmaps
          </div>

          <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-slate-950 leading-[1.1]">
            Understand how your resume matches{" "}
            <span className="bg-gradient-to-r from-indigo-600 to-violet-600 bg-clip-text text-transparent">
              every target role
            </span>
          </h1>

          <p className="mt-6 text-lg text-slate-600 max-w-2xl mx-auto leading-relaxed">
            Upload your PDF or Word resume, paste any job description, and get a transparent,
            explainable compatibility breakdown—alongside honest AI resume improvements, role
            recommendations, and a personalized learning roadmap.
          </p>

          <div className="mt-9 flex flex-col sm:flex-row items-center justify-center gap-3.5">
            <Link
              to={isAuthenticated ? "/analyze" : "/register"}
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-semibold text-sm shadow-elevated transition-all"
            >
              Analyze Your Resume Free
              <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              to={isAuthenticated ? "/dashboard" : "/login"}
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl bg-white border border-slate-200 hover:border-slate-300 text-slate-700 font-semibold text-sm shadow-subtle transition-all"
            >
              View Live Workspace
            </Link>
          </div>

          <div className="mt-10 flex flex-wrap items-center justify-center gap-x-8 gap-y-3 text-xs font-medium text-slate-500">
            <span className="inline-flex items-center gap-1.5">
              <CheckCircle2 className="h-4 w-4 text-emerald-500" />
              PDF &amp; DOCX Parsing
            </span>
            <span className="inline-flex items-center gap-1.5">
              <CheckCircle2 className="h-4 w-4 text-emerald-500" />
              Zero Fabricated Credentials
            </span>
            <span className="inline-flex items-center gap-1.5">
              <CheckCircle2 className="h-4 w-4 text-emerald-500" />
              Downloadable PDF &amp; JSON Reports
            </span>
          </div>
        </div>
      </section>

      {/* Feature Grid */}
      <section className="max-w-7xl mx-auto px-4 sm:px-8 pb-20">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {FEATURES.map(({ icon: Icon, title, description }) => (
            <div
              key={title}
              className="p-6 rounded-2xl bg-white border border-slate-200/80 shadow-card hover:shadow-elevated transition-shadow"
            >
              <div className="h-10 w-10 rounded-xl bg-indigo-50 border border-indigo-100 flex items-center justify-center mb-4">
                <Icon className="h-5 w-5 text-indigo-600" />
              </div>
              <h3 className="text-lg font-bold text-slate-900">{title}</h3>
              <p className="text-sm text-slate-600 mt-2 leading-relaxed">{description}</p>
            </div>
          ))}
        </div>

        {/* Ethics & Transparency Banner */}
        <div className="mt-10 p-6 rounded-2xl bg-slate-900 text-white flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div className="flex items-start gap-4">
            <div className="h-10 w-10 rounded-xl bg-indigo-500/20 border border-indigo-400/30 flex items-center justify-center shrink-0">
              <ShieldCheck className="h-5 w-5 text-indigo-300" />
            </div>
            <div>
              <h4 className="text-base font-semibold">Built for Transparency &amp; Career Integrity</h4>
              <p className="text-sm text-slate-300 mt-1 max-w-2xl">
                Our compatibility metric is an estimated NLP alignment score—never presented as an
                employer&apos;s proprietary ATS verdict—and our recommender never fabricates fake
                skills, degrees, or work history.
              </p>
            </div>
          </div>
          <Link
            to={isAuthenticated ? "/dashboard" : "/register"}
            className="shrink-0 px-5 py-2.5 rounded-xl bg-white text-slate-900 text-sm font-semibold hover:bg-slate-100 transition-colors"
          >
            Create Free Account
          </Link>
        </div>
      </section>
    </div>
  );
}
