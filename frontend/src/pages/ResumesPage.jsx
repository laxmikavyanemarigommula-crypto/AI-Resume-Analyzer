import React, { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  FileText,
  Sparkles,
  Trash2,
  Upload,
} from "lucide-react";
import api, { extractErrorMessage } from "../api/client";
import { ResumeParsedView } from "../components/analysis/ResumeParsedView";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card, CardHeader } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { ErrorState } from "../components/ui/ErrorState";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { useToast } from "../context/ToastContext";

export function ResumesPage() {
  const toast = useToast();
  const navigate = useNavigate();
  const fileInputRef = useRef(null);

  const [resumes, setResumes] = useState([]);
  const [selectedResume, setSelectedResume] = useState(null);
  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [dragActive, setDragActive] = useState(false);
  const [error, setError] = useState("");

  const fetchResumeDetail = useCallback(async (id) => {
    setDetailLoading(true);
    try {
      const { data } = await api.get(`/resumes/${id}`);
      setSelectedResume(data);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Failed to load resume details."));
    } finally {
      setDetailLoading(false);
    }
  }, [toast]);

  const fetchResumes = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const { data } = await api.get("/resumes");
      setResumes(data);
      if (data.length > 0) {
        fetchResumeDetail(data[0].id);
      } else {
        setSelectedResume(null);
      }
    } catch (err) {
      setError(extractErrorMessage(err, "Unable to fetch your resumes."));
    } finally {
      setLoading(false);
    }
  }, [fetchResumeDetail]);

  useEffect(() => {
    fetchResumes();
  }, [fetchResumes]);

  const handleUploadFile = async (file) => {
    if (!file) return;
    const ext = file.name.split(".").pop()?.toLowerCase();
    if (!["pdf", "docx"].includes(ext)) {
      toast.error("Only PDF (.pdf) and Word (.docx) resumes are supported.");
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      toast.error("File exceeds the 5 MB upload limit.");
      return;
    }

    setUploading(true);
    const formData = new FormData();
    formData.append("file", file);

    try {
      const { data } = await api.post("/resumes/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      if (data.extraction_status === "ocr_required") {
        toast.info("Scanned PDF detected — OCR is required for full text extraction.");
      } else {
        toast.success(`Parsed "${data.original_filename}" successfully!`);
      }
      setSelectedResume(data);
      const listRes = await api.get("/resumes");
      setResumes(listRes.data);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Failed to upload resume."));
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  };

  const handleDelete = async (id) => {
    try {
      await api.delete(`/resumes/${id}`);
      toast.success("Resume deleted.");
      const updated = resumes.filter((r) => r.id !== id);
      setResumes(updated);
      if (selectedResume?.id === id) {
        if (updated.length > 0) {
          fetchResumeDetail(updated[0].id);
        } else {
          setSelectedResume(null);
        }
      }
    } catch (err) {
      toast.error(extractErrorMessage(err, "Could not delete resume."));
    }
  };

  if (loading) return <LoadingSpinner label="Loading your resume vault..." fullHeight />;
  if (error) return <ErrorState message={error} onRetry={fetchResumes} />;

  return (
    <div className="space-y-6 animate-fade-up">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Resume Vault &amp; NLP Parser</h1>
        <p className="text-sm text-slate-500 mt-1">
          Upload PDF or Word (.docx) resumes to automatically extract sections, skills, and raw text.
        </p>
      </div>

      {/* Upload Dropzone */}
      <Card>
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setDragActive(true);
          }}
          onDragLeave={() => setDragActive(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragActive(false);
            const dropped = e.dataTransfer.files?.[0];
            if (dropped) handleUploadFile(dropped);
          }}
          className={`border-2 border-dashed rounded-2xl p-8 text-center transition-all ${
            dragActive
              ? "border-indigo-500 bg-indigo-50/50"
              : "border-slate-200 bg-slate-50/50 hover:border-slate-300"
          }`}
        >
          <div className="mx-auto h-12 w-12 rounded-2xl bg-white border border-slate-200 shadow-subtle flex items-center justify-center mb-3">
            <Upload className="h-5 w-5 text-indigo-600" />
          </div>
          <h3 className="text-sm font-semibold text-slate-900">
            Drag and drop your resume here, or browse files
          </h3>
          <p className="text-xs text-slate-500 mt-1">
            Accepted formats: <span className="font-medium">.pdf</span>,{" "}
            <span className="font-medium">.docx</span> (max 5 MB). Scanned image-only PDFs are
            automatically flagged when OCR is required.
          </p>
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.docx"
            className="hidden"
            onChange={(e) => handleUploadFile(e.target.files?.[0])}
          />
          <div className="mt-4">
            <Button
              variant="brand"
              loading={uploading}
              onClick={() => fileInputRef.current?.click()}
            >
              <Upload className="h-4 w-4" />
              {uploading ? "Uploading & Parsing..." : "Select PDF or DOCX"}
            </Button>
          </div>
        </div>
      </Card>

      {resumes.length === 0 ? (
        <EmptyState
          icon={FileText}
          title="No resumes uploaded yet"
          description="Upload your first PDF or DOCX resume above to inspect extracted candidate details and categorized skills."
        />
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Resume List */}
          <div className="lg:col-span-4 space-y-3">
            <Card padding="p-4">
              <CardHeader
                title={`Uploaded Resumes (${resumes.length})`}
                subtitle="Select a resume to inspect"
              />
              <div className="space-y-2">
                {resumes.map((r) => {
                  const active = selectedResume?.id === r.id;
                  return (
                    <div
                      key={r.id}
                      onClick={() => fetchResumeDetail(r.id)}
                      className={`p-3.5 rounded-xl border cursor-pointer transition-all ${
                        active
                          ? "border-indigo-500 bg-indigo-50/40 shadow-subtle"
                          : "border-slate-200/80 bg-white hover:border-slate-300"
                      }`}
                    >
                      <div className="flex items-start justify-between gap-2">
                        <div className="min-w-0">
                          <p className="text-sm font-semibold text-slate-900 truncate">
                            {r.original_filename}
                          </p>
                          <p className="text-xs text-slate-500 mt-0.5">
                            {r.file_type.toUpperCase()} • {(r.file_size_bytes / 1024).toFixed(0)} KB •{" "}
                            {r.word_count} words
                          </p>
                        </div>
                        <button
                          type="button"
                          onClick={(e) => {
                            e.stopPropagation();
                            handleDelete(r.id);
                          }}
                          className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50"
                          title="Delete resume"
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </div>
                      <div className="flex items-center gap-2 mt-2.5">
                        <Badge
                          tone={
                            r.extraction_status === "success"
                              ? "success"
                              : r.extraction_status === "ocr_required"
                              ? "warning"
                              : "neutral"
                          }
                        >
                          {r.extraction_status === "ocr_required"
                            ? "OCR Required"
                            : r.extraction_status}
                        </Badge>
                        <Badge tone="brand">{r.skill_count} skills</Badge>
                      </div>
                    </div>
                  );
                })}
              </div>
            </Card>
          </div>

          {/* Resume Detail Inspector */}
          <div className="lg:col-span-8">
            <Card>
              {detailLoading ? (
                <LoadingSpinner label="Loading parsed resume..." />
              ) : selectedResume ? (
                <div>
                  <div className="flex flex-wrap items-center justify-between gap-3 pb-4 mb-5 border-b border-slate-100">
                    <div>
                      <h2 className="text-base font-bold text-slate-900">
                        {selectedResume.original_filename}
                      </h2>
                      <p className="text-xs text-slate-500">
                        Uploaded {new Date(selectedResume.created_at).toLocaleString()}
                      </p>
                    </div>
                    <Button
                      variant="primary"
                      size="sm"
                      disabled={selectedResume.extraction_status === "ocr_required"}
                      onClick={() => navigate(`/analyze?resumeId=${selectedResume.id}`)}
                    >
                      <Sparkles className="h-3.5 w-3.5" />
                      Match Against Job Description
                    </Button>
                  </div>
                  <ResumeParsedView resume={selectedResume} />
                </div>
              ) : null}
            </Card>
          </div>
        </div>
      )}
    </div>
  );
}
