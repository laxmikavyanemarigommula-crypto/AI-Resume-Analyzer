import React, { useState } from "react";
import {
  AlertTriangle,
  Award,
  Briefcase,
  Code2,
  Eye,
  FolderGit2,
  GraduationCap,
  Mail,
  MapPin,
  Phone,
  Sparkles,
  Trophy,
  User,
} from "lucide-react";
import { Badge } from "../ui/Badge";
import { SkillsCategoryGrid } from "./SkillsCategoryGrid";

function SectionList({ icon: Icon, title, items }) {
  if (!items || items.length === 0) return null;
  return (
    <div className="border-t border-slate-100 pt-5">
      <h4 className="flex items-center gap-2 text-sm font-semibold text-slate-900 mb-3">
        <Icon className="h-4 w-4 text-indigo-600" />
        {title}
      </h4>
      <ul className="space-y-2">
        {items.map((item, idx) => (
          <li
            key={idx}
            className="text-sm text-slate-700 leading-relaxed pl-3 border-l-2 border-slate-200"
          >
            {item}
          </li>
        ))}
      </ul>
    </div>
  );
}

export function ResumeParsedView({ resume }) {
  const [showRaw, setShowRaw] = useState(false);

  if (!resume) return null;
  const parsed = resume.parsed_data || {};
  const candidate = parsed.candidate_info || {};
  const contact = parsed.contact_info || {};

  return (
    <div className="space-y-6">
      {/* Extraction status alert for scanned PDFs / partial */}
      {resume.extraction_status !== "success" && (
        <div className="flex items-start gap-3 p-4 rounded-xl border border-amber-200 bg-amber-50 text-amber-950">
          <AlertTriangle className="h-5 w-5 text-amber-600 shrink-0 mt-0.5" />
          <div>
            <p className="text-sm font-semibold">
              {resume.extraction_status === "ocr_required"
                ? "OCR Required — Scanned PDF Detected"
                : "Extraction Notice"}
            </p>
            <p className="text-sm text-amber-900/90 mt-1 leading-relaxed">
              {resume.extraction_message}
            </p>
          </div>
        </div>
      )}

      {/* Candidate & Contact Header */}
      <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200/80">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <div className="flex items-center gap-2">
              <User className="h-4 w-4 text-indigo-600" />
              <h3 className="text-lg font-bold text-slate-900">
                {candidate.name || "Name not explicitly detected"}
              </h3>
            </div>
            <div className="flex flex-wrap items-center gap-x-5 gap-y-2 mt-2.5 text-xs text-slate-600">
              {contact.email && (
                <span className="inline-flex items-center gap-1.5">
                  <Mail className="h-3.5 w-3.5 text-slate-400" />
                  {contact.email}
                </span>
              )}
              {contact.phone && (
                <span className="inline-flex items-center gap-1.5">
                  <Phone className="h-3.5 w-3.5 text-slate-400" />
                  {contact.phone}
                </span>
              )}
              {candidate.location && (
                <span className="inline-flex items-center gap-1.5">
                  <MapPin className="h-3.5 w-3.5 text-slate-400" />
                  {candidate.location}
                </span>
              )}
              {candidate.estimated_years_experience != null && (
                <Badge tone="brand">
                  ~{candidate.estimated_years_experience} yrs exp detected
                </Badge>
              )}
            </div>
            <div className="flex flex-wrap gap-2 mt-3">
              {contact.linkedin && <Badge tone="sky">{contact.linkedin}</Badge>}
              {contact.github && <Badge tone="neutral">{contact.github}</Badge>}
              {(contact.other_urls || []).map((url) => (
                <Badge key={url} tone="neutral">
                  {url}
                </Badge>
              ))}
            </div>
          </div>

          <button
            type="button"
            onClick={() => setShowRaw((v) => !v)}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-slate-200 bg-white text-xs font-medium text-slate-700 hover:bg-slate-50"
          >
            <Eye className="h-3.5 w-3.5" />
            {showRaw ? "Hide Extracted Text" : "View Extracted Text"}
          </button>
        </div>
      </div>

      {showRaw && (
        <div className="rounded-xl border border-slate-200 bg-slate-950 text-slate-100 p-4">
          <p className="text-xs font-medium text-slate-400 mb-2">
            Extracted Document Text ({resume.word_count} words, {resume.page_count} page(s))
          </p>
          <pre className="text-xs whitespace-pre-wrap font-mono leading-relaxed max-h-72 overflow-y-auto">
            {resume.raw_text || "(No selectable text extracted)"}
          </pre>
        </div>
      )}

      {/* Summary */}
      {parsed.summary && (
        <div>
          <h4 className="flex items-center gap-2 text-sm font-semibold text-slate-900 mb-2">
            <Sparkles className="h-4 w-4 text-indigo-600" />
            Extracted Summary / Objective
          </h4>
          <p className="text-sm text-slate-700 leading-relaxed bg-white p-4 rounded-xl border border-slate-200/80">
            {parsed.summary}
          </p>
        </div>
      )}

      {/* Categorized Skills */}
      <div>
        <h4 className="flex items-center gap-2 text-sm font-semibold text-slate-900 mb-3">
          <Code2 className="h-4 w-4 text-indigo-600" />
          Extracted Skills by Category
        </h4>
        <SkillsCategoryGrid skillsByCategory={resume.skills_by_category} />
      </div>

      <SectionList icon={Briefcase} title="Work Experience" items={parsed.work_experience} />
      <SectionList icon={Briefcase} title="Internships" items={parsed.internships} />
      <SectionList icon={FolderGit2} title="Projects" items={parsed.projects} />
      <SectionList icon={GraduationCap} title="Education" items={parsed.education} />
      <SectionList icon={Award} title="Certifications" items={parsed.certifications} />
      <SectionList icon={Trophy} title="Achievements & Awards" items={parsed.achievements} />
    </div>
  );
}
