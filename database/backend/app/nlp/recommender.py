"""Personalized resume improvement, job role, and career roadmap recommendation engine."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple

from app.nlp.claude_client import generate_claude_improvements
from app.nlp.skill_taxonomy import (
    CERTIFICATION_SUGGESTIONS_BY_SKILL,
    JOB_ROLE_PROFILES,
    WEAK_ACTION_VERBS,
    flatten_skills,
)


def _detect_weak_verbs(resume_text: str) -> List[Tuple[str, List[str]]]:
    found: List[Tuple[str, List[str]]] = []
    lower = resume_text.lower()
    for weak, replacements in WEAK_ACTION_VERBS.items():
        if re.search(r"\b" + re.escape(weak) + r"\b", lower):
            found.append((weak, replacements))
    return found


def _has_quantified_metrics(resume_text: str) -> bool:
    return bool(re.search(r"\b\d+%|\b\d+x\b|\$\d+|\b\d+\s*(?:ms|sec|users|requests|hours|days)\b", resume_text, re.IGNORECASE))


def generate_resume_improvements(
    resume_text: str,
    parsed_resume: Dict[str, Any],
    job_title: str,
    jd_text: str,
    ats_result: Dict[str, Any],
    use_claude: bool = False,
) -> Tuple[List[Dict[str, Any]], str]:
    """Generate personalized, non-fabricating resume improvement recommendations."""
    if use_claude:
        claude_recs = generate_claude_improvements(
            resume_text=resume_text,
            parsed_resume=parsed_resume,
            job_title=job_title,
            jd_text=jd_text,
            missing_skills=ats_result.get("missing_skills", []),
            missing_keywords=ats_result.get("missing_keywords", []),
        )
        if claude_recs:
            return claude_recs, "claude_api"

    recs: List[Dict[str, Any]] = []
    resume_skills = flatten_skills(parsed_resume.get("all_skills_by_category") or {})
    missing_skills = ats_result.get("missing_skills") or []
    missing_keywords = ats_result.get("missing_keywords") or []

    # 1. Summary improvement
    summary = parsed_resume.get("summary")
    if not summary:
        top_skills_preview = ", ".join(resume_skills[:4]) if resume_skills else "your verified technical stack"
        recs.append(
            {
                "rec_type": "resume_improvement",
                "category": "Summary",
                "title": "Add a tailored 2–3 sentence Professional Summary",
                "description": (
                    f"Your resume does not currently show a dedicated Summary section. Add a concise summary "
                    f"at the top highlighting your real background in {top_skills_preview} and how it aligns "
                    f"with the {job_title} role—without overstating experience."
                ),
                "priority": "high",
                "metadata_json": {"section": "summary"},
            }
        )
    elif len(summary.split()) < 18:
        recs.append(
            {
                "rec_type": "resume_improvement",
                "category": "Summary",
                "title": "Expand your Professional Summary with role-specific focus",
                "description": (
                    f"Your summary is brief ({len(summary.split())} words). Expand it slightly to connect your "
                    f"proven strengths ({', '.join(resume_skills[:4]) or 'core skills'}) directly to {job_title} "
                    "deliverables."
                ),
                "priority": "medium",
                "metadata_json": {"section": "summary"},
            }
        )

    # 2. Project descriptions & measurable impact
    projects = parsed_resume.get("projects") or []
    has_metrics = _has_quantified_metrics(resume_text)
    if not projects:
        recs.append(
            {
                "rec_type": "resume_improvement",
                "category": "Projects",
                "title": "Include a dedicated Projects section with architecture & outcomes",
                "description": (
                    "No standalone Projects section was detected. If you have built academic, open-source, or "
                    "workplace projects, present 2–3 key projects with the exact tools used, your personal "
                    "contribution, and verifiable outcomes."
                ),
                "priority": "high",
                "metadata_json": {"section": "projects"},
            }
        )
    elif not has_metrics:
        recs.append(
            {
                "rec_type": "resume_improvement",
                "category": "Projects",
                "title": "Quantify real impact inside project & experience bullets",
                "description": (
                    "Your bullets describe tasks clearly, but few measurable metrics (e.g., latency reduction, "
                    "test coverage %, dataset size, or user count) were detected. Add accurate numbers from "
                    "your actual work to make impact concrete—never invent figures."
                ),
                "priority": "medium",
                "metadata_json": {"section": "projects"},
            }
        )

    # 3. Stronger action verbs
    weak_verbs = _detect_weak_verbs(resume_text)
    if weak_verbs:
        examples = [f'"{w}" → {", ".join(alts[:3])}' for w, alts in weak_verbs[:4]]
        recs.append(
            {
                "rec_type": "resume_improvement",
                "category": "Action Verbs",
                "title": "Replace passive phrasing with stronger engineering action verbs",
                "description": (
                    "Detected passive phrases in your resume. Consider upgrading them to stronger, accurate "
                    "action verbs: " + " | ".join(examples) + "."
                ),
                "priority": "medium",
                "metadata_json": {"replacements": {w: alts for w, alts in weak_verbs[:4]}},
            }
        )
    else:
        recs.append(
            {
                "rec_type": "resume_improvement",
                "category": "Action Verbs",
                "title": "Maintain crisp action-verb-first bullet structure",
                "description": (
                    "Lead every bullet point with a strong past-tense or present-tense action verb "
                    "(e.g., Architected, Automated, Optimized, Validated) followed by the technology and result."
                ),
                "priority": "low",
                "metadata_json": {"examples": ["Architected", "Automated", "Optimized", "Streamlined"]},
            }
        )

    # 4. Missing keywords
    if missing_keywords or missing_skills:
        kw_sample = (missing_skills[:5] + missing_keywords[:5])[:8]
        recs.append(
            {
                "rec_type": "resume_improvement",
                "category": "Missing Keywords",
                "title": "Bridge missing terminology truthfully where you have hands-on exposure",
                "description": (
                    f"The job description emphasizes terms not found in your resume: {', '.join(kw_sample)}. "
                    "Only add keywords for technologies or practices you have genuinely used; for unfamiliar "
                    "items, treat them as learning goals rather than claiming them on your resume."
                ),
                "priority": "high" if len(missing_skills) >= 3 else "medium",
                "metadata_json": {"keywords": kw_sample},
            }
        )

    # 5. Skill presentation
    tech_skills = parsed_resume.get("technical_skills") or {}
    if len(tech_skills) <= 1:
        recs.append(
            {
                "rec_type": "resume_improvement",
                "category": "Skill Presentation",
                "title": "Group technical skills into clean scannable categories",
                "description": (
                    "Organize your Skills section into clear sub-rows (Languages, Frameworks, Databases, "
                    "Cloud & DevOps, Tools) so recruiters and automated parsers can scan your stack in seconds."
                ),
                "priority": "medium",
                "metadata_json": {"section": "skills"},
            }
        )

    # 6. Relevant certifications
    certs = parsed_resume.get("certifications") or []
    cert_ideas = [
        CERTIFICATION_SUGGESTIONS_BY_SKILL[s]
        for s in missing_skills
        if s in CERTIFICATION_SUGGESTIONS_BY_SKILL
    ]
    if not certs or cert_ideas:
        cert_text = (
            "; ".join(dict.fromkeys(cert_ideas[:3]))
            if cert_ideas
            else "verified industry credentials aligned with your target stack (e.g., AWS, SQL, or Python)"
        )
        recs.append(
            {
                "rec_type": "resume_improvement",
                "category": "Certifications",
                "title": "Earn and highlight role-aligned certifications",
                "description": (
                    f"Relevant certifications you could pursue next (do not list until earned): {cert_text}."
                ),
                "priority": "low",
                "metadata_json": {"suggested_certifications": cert_ideas[:3]},
            }
        )

    # 7. Section-by-section completeness check
    missing_sections = []
    if not parsed_resume.get("education"):
        missing_sections.append("Education")
    if not parsed_resume.get("contact_info", {}).get("linkedin") and not parsed_resume.get("contact_info", {}).get("github"):
        missing_sections.append("LinkedIn / GitHub links")
    if missing_sections:
        recs.append(
            {
                "rec_type": "resume_improvement",
                "category": "Section Audit",
                "title": f"Complete missing profile elements: {', '.join(missing_sections)}",
                "description": (
                    f"Our parser could not find: {', '.join(missing_sections)}. Adding verified links to "
                    "your GitHub portfolio or LinkedIn profile strengthens recruiter confidence."
                ),
                "priority": "medium",
                "metadata_json": {"missing_sections": missing_sections},
            }
        )

    return recs, "local_nlp"


def recommend_job_roles(parsed_resume: Dict[str, Any], top_n: int = 5) -> List[Dict[str, Any]]:
    """Recommend best-matching job roles based on detected skills with clear explanations."""
    candidate_skills = set(flatten_skills(parsed_resume.get("all_skills_by_category") or {}))
    scored_roles: List[Tuple[float, Dict[str, Any], List[str], List[str]]] = []

    for profile in JOB_ROLE_PROFILES:
        core = list(profile["core_skills"])
        bonus = list(profile["bonus_skills"])
        matched_core = [s for s in core if s in candidate_skills]
        matched_bonus = [s for s in bonus if s in candidate_skills]
        missing_core = [s for s in core if s not in candidate_skills]

        core_ratio = len(matched_core) / max(1, len(core))
        bonus_ratio = len(matched_bonus) / max(1, len(bonus))
        fit_score = round((0.70 * core_ratio + 0.30 * bonus_ratio) * 100.0, 1)

        scored_roles.append((fit_score, profile, matched_core + matched_bonus, missing_core))

    scored_roles.sort(key=lambda item: (-item[0], -len(item[2])))

    recommendations: List[Dict[str, Any]] = []
    for fit_score, profile, matched, missing_core in scored_roles[:top_n]:
        role_name = str(profile["role"])
        matched_str = ", ".join(matched[:6]) if matched else "foundational transferable skills"
        gap_str = (
            f" Learning {', '.join(missing_core[:3])} would further strengthen your candidacy."
            if missing_core
            else " You already cover all core baseline skills for this role."
        )
        priority = "high" if fit_score >= 60 else ("medium" if fit_score >= 35 else "low")

        recommendations.append(
            {
                "rec_type": "job_role",
                "category": "Role Match",
                "title": role_name,
                "description": (
                    f"Estimated {fit_score:.0f}% skill alignment based on your detected proficiency in "
                    f"{matched_str}.{gap_str}"
                ),
                "priority": priority,
                "metadata_json": {
                    "fit_score": fit_score,
                    "matched_skills": matched,
                    "missing_core_skills": missing_core,
                    "recommended_certifications": profile["certifications"],
                    "suggested_projects": profile["projects"],
                },
            }
        )

    return recommendations


def generate_career_roadmap(
    parsed_resume: Dict[str, Any],
    ats_result: Dict[str, Any],
    role_recommendations: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Generate skill gaps, learning priorities, project ideas, certifications, and 30/60/90-day roadmap."""
    roadmap: List[Dict[str, Any]] = []
    missing_skills = ats_result.get("missing_skills") or []

    # Top role profile for extra project/cert guidance
    top_role = role_recommendations[0] if role_recommendations else None
    top_role_meta = (top_role or {}).get("metadata_json") or {}
    top_role_name = (top_role or {}).get("title", "Target Software Role")

    # 1. Skill Gaps & Learning Priorities
    if missing_skills:
        high_priority = missing_skills[:3]
        medium_priority = missing_skills[3:6]
        roadmap.append(
            {
                "rec_type": "career_roadmap",
                "category": "Skill Gap & Priorities",
                "title": f"Priority 1 Skills to Learn: {', '.join(high_priority)}",
                "description": (
                    f"These skills are explicitly requested in your target job description but absent from "
                    f"your resume. Focus first on {', '.join(high_priority)}"
                    + (f", followed by {', '.join(medium_priority)}." if medium_priority else ".")
                ),
                "priority": "high",
                "metadata_json": {
                    "high_priority_skills": high_priority,
                    "medium_priority_skills": medium_priority,
                },
            }
        )
    else:
        missing_core = top_role_meta.get("missing_core_skills") or []
        if missing_core:
            roadmap.append(
                {
                    "rec_type": "career_roadmap",
                    "category": "Skill Gap & Priorities",
                    "title": f"Strengthen core skills for {top_role_name}: {', '.join(missing_core[:3])}",
                    "description": (
                        f"Your resume matches the target job well. To broaden opportunities as a {top_role_name}, "
                        f"deepen hands-on skills in {', '.join(missing_core[:3])}."
                    ),
                    "priority": "medium",
                    "metadata_json": {"high_priority_skills": missing_core[:3]},
                }
            )

    # 2. Relevant Projects to Build
    suggested_projects = top_role_meta.get("suggested_projects") or [
        "Build and deploy a documented end-to-end project incorporating your target stack with unit tests and README architecture diagrams."
    ]
    roadmap.append(
        {
            "rec_type": "career_roadmap",
            "category": "Portfolio Projects",
            "title": f"Build high-signal portfolio projects for {top_role_name}",
            "description": " ".join(suggested_projects[:2]),
            "priority": "high",
            "metadata_json": {"projects": suggested_projects},
        }
    )

    # 3. Recommended Certifications
    cert_list: List[str] = []
    for skill in missing_skills[:5]:
        if skill in CERTIFICATION_SUGGESTIONS_BY_SKILL:
            cert_list.append(CERTIFICATION_SUGGESTIONS_BY_SKILL[skill])
    for cert in top_role_meta.get("recommended_certifications") or []:
        if cert not in cert_list:
            cert_list.append(cert)

    if cert_list:
        roadmap.append(
            {
                "rec_type": "career_roadmap",
                "category": "Certifications",
                "title": "Recommended Certifications to Validate Expertise",
                "description": "Consider earning one of these recognized credentials: " + " | ".join(cert_list[:3]),
                "priority": "medium",
                "metadata_json": {"certifications": cert_list[:4]},
            }
        )

    # 4. 30-60-90 Day Career Improvement Roadmap
    focus_skills = ", ".join(missing_skills[:2]) if missing_skills else f"advanced {top_role_name} patterns"
    roadmap.append(
        {
            "rec_type": "career_roadmap",
            "category": "Career Roadmap (30-60-90 Days)",
            "title": "Phased Career Improvement Plan",
            "description": (
                f"Days 1–30: Refine resume summary, quantify existing project outcomes, and begin structured practice in {focus_skills}. "
                f"Days 31–60: Build and deploy 1 production-style portfolio project with tests and CI/CD demonstrating {focus_skills}. "
                f"Days 61–90: Complete mock technical interviews, prepare a targeted certification, and re-run resume compatibility checks per role."
            ),
            "priority": "medium",
            "metadata_json": {
                "phases": [
                    {"phase": "Days 1-30", "goal": f"Resume polish & fundamentals in {focus_skills}"},
                    {"phase": "Days 31-60", "goal": f"Ship a tested portfolio project using {focus_skills}"},
                    {"phase": "Days 61-90", "goal": "Certification prep, GitHub showcase & targeted applications"},
                ]
            },
        }
    )

    return roadmap
