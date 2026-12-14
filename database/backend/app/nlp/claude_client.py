"""Optional Anthropic Claude API client for enhanced resume improvement insights."""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, List, Optional

from app.config import get_settings

logger = logging.getLogger(__name__)


def generate_claude_improvements(
    resume_text: str,
    parsed_resume: Dict[str, Any],
    job_title: str,
    jd_text: str,
    missing_skills: List[str],
    missing_keywords: List[str],
) -> Optional[List[Dict[str, Any]]]:
    """Call Anthropic Claude API if configured; returns structured recommendations or None on unavailability."""
    settings = get_settings()
    if not settings.claude_enabled:
        return None

    try:
        import anthropic

        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        prompt = (
            "You are an ethical, expert technical career coach. Analyze the candidate's resume against the target job.\n"
            "STRICT RULE: Never fabricate, invent, or suggest claiming experience, degrees, certifications, or metrics "
            "the candidate does not possess. Base every suggestion strictly on the provided resume text.\n\n"
            f"Target Role: {job_title}\n"
            f"Missing Skills in JD: {', '.join(missing_skills[:12]) or 'None'}\n"
            f"Missing Keywords in JD: {', '.join(missing_keywords[:12]) or 'None'}\n\n"
            f"Resume Text (truncated to 3500 chars):\n{resume_text[:3500]}\n\n"
            f"Job Description (truncated to 2500 chars):\n{jd_text[:2500]}\n\n"
            "Return ONLY a JSON array of 4 to 6 objects with keys: "
            "`category` (one of: Summary, Projects, Action Verbs, Keywords, Skills Presentation, Certifications), "
            "`title`, `description`, `priority` (high|medium|low)."
        )

        message = client.messages.create(
            model=settings.CLAUDE_MODEL,
            max_tokens=900,
            temperature=0.2,
            messages=[{"role": "user", "content": prompt}],
        )
        raw_content = "".join(
            block.text for block in message.content if getattr(block, "type", "") == "text"
        ).strip()

        # Extract JSON array even if wrapped in markdown fences
        start = raw_content.find("[")
        end = raw_content.rfind("]")
        if start == -1 or end == -1:
            return None

        parsed = json.loads(raw_content[start : end + 1])
        cleaned: List[Dict[str, Any]] = []
        for item in parsed:
            if isinstance(item, dict) and item.get("title") and item.get("description"):
                priority = str(item.get("priority", "medium")).lower()
                if priority not in {"high", "medium", "low"}:
                    priority = "medium"
                cleaned.append(
                    {
                        "rec_type": "resume_improvement",
                        "category": str(item.get("category", "General"))[:80],
                        "title": str(item["title"])[:255],
                        "description": str(item["description"]),
                        "priority": priority,
                        "metadata_json": {"source": "claude_api"},
                    }
                )
        return cleaned or None
    except Exception as exc:
        logger.warning("Claude API call failed (%s); falling back to local NLP recommender.", exc)
        return None
