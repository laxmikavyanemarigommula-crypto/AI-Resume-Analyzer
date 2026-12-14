# REST API Documentation

Base URL (local dev): `http://127.0.0.1:8000`
Interactive Swagger UI: `http://127.0.0.1:8000/docs`

All endpoints except `/api/health`, `/api/auth/register`, and `/api/auth/login` require `Authorization: Bearer <jwt_token>`.

## Health
- `GET /api/health` — Returns service status, active database dialect (`mysql` or `sqlite`), spaCy NER availability, and optional Claude API configuration status.

## Authentication & Profile
- `POST /api/auth/register` — Register a new user and return JWT + user profile.
- `POST /api/auth/login` — Authenticate with email/password and return JWT + user profile.
- `POST /api/auth/logout` — Stateless logout acknowledgement.
- `GET /api/auth/me` — Fetch current authenticated user profile.
- `PUT /api/auth/profile` — Update `full_name`, `headline`, `target_role`, `experience_level`, `location`, `bio`.
- `PUT /api/auth/password` — Verify current password and update password hash.

## Resumes
- `POST /api/resumes/upload` (`multipart/form-data`, field `file`) — Validate PDF/DOCX magic bytes & size (max 5 MB), extract text, detect scanned PDFs (`ocr_required`), parse sections & categorized skills.
- `GET /api/resumes` — List uploaded resumes for the current user.
- `GET /api/resumes/{resume_id}` — Get full extracted text, parsed sections, and categorized skills.
- `DELETE /api/resumes/{resume_id}` — Delete resume record and stored file.

## Job Descriptions
- `POST /api/jobs` — Parse and save a job description (`title`, `company`, `raw_text`).
- `GET /api/jobs` — List saved job descriptions.
- `GET /api/jobs/{job_id}` — Fetch single job description.
- `DELETE /api/jobs/{job_id}` — Delete job description.

## ATS Analyses, History & Reports
- `POST /api/analyses` — Run explainable ATS analysis, resume improvements, job role recommendations, and career roadmap (`resume_id`, `job_title`, `company`, `job_description_text` or `job_description_id`, `use_claude`).
- `GET /api/analyses` — List analysis history for the current user.
- `GET /api/analyses/compare?ids=1,2` — Compare 2 or more analyses (score delta, newly matched skills, persistent missing skills).
- `GET /api/analyses/{analysis_id}` — Fetch full analysis report and recommendations.
- `GET /api/analyses/{analysis_id}/report?format=pdf|json` — Download ReportLab PDF or JSON report.
- `DELETE /api/analyses/{analysis_id}` — Delete analysis record.

## Dashboard
- `GET /api/dashboard` — Aggregated metrics (total resumes, total analyses, average score, highest score, detected skills, top missing skills, score trend, recent analyses, recommended roles, improvements, roadmap).
