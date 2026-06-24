"""
🧠 Skill Analyzer — Identify skill gaps between resume and job requirements.
Uses local keyword matching + optional Gemini for deeper analysis.
"""

import os
import re
from typing import Optional

from dotenv import load_dotenv

from config.prompts import SKILL_GAP_PROMPT
from utils.logger import setup_logger

logger = setup_logger("skill_analyzer")

load_dotenv()

# Common skill categories for matching
TECH_SKILLS = {
    "languages": [
        "python", "java", "javascript", "typescript", "c++", "c#",
        "go", "rust", "ruby", "php", "swift", "kotlin", "scala", "r",
    ],
    "frameworks": [
        "react", "angular", "vue", "django", "flask", "fastapi",
        "spring", "node.js", "express", "next.js", "tensorflow",
        "pytorch", "scikit-learn", "pandas", "numpy",
    ],
    "databases": [
        "sql", "mysql", "postgresql", "mongodb", "redis",
        "elasticsearch", "cassandra", "dynamodb", "sqlite",
    ],
    "cloud": [
        "aws", "azure", "gcp", "docker", "kubernetes",
        "terraform", "jenkins", "ci/cd",
    ],
    "ai_ml": [
        "machine learning", "deep learning", "nlp",
        "computer vision", "data science", "neural networks",
        "transformers", "llm", "generative ai", "reinforcement learning",
    ],
    "tools": [
        "git", "linux", "jira", "confluence", "figma",
        "postman", "swagger", "grafana", "prometheus",
    ],
}


def analyze_skill_gap(
    resume_skills: list[str], jd_text: str
) -> dict:
    """
    Analyze skill gap between resume and job description.

    Args:
        resume_skills: List of skills from the candidate's resume
        jd_text: Full text of the job description

    Returns:
        Dict with matching_skills, missing_skills, match_percentage
    """
    jd_lower = jd_text.lower()
    resume_skills_lower = [s.lower() for s in resume_skills]

    # Extract required skills from JD
    jd_skills = set()
    for category, skills in TECH_SKILLS.items():
        for skill in skills:
            if skill.lower() in jd_lower:
                jd_skills.add(skill)

    # Find matches and gaps
    matching = [s for s in jd_skills if s.lower() in resume_skills_lower]
    missing = [s for s in jd_skills if s.lower() not in resume_skills_lower]

    total = len(jd_skills) if jd_skills else 1
    match_pct = round((len(matching) / total) * 100, 2)

    result = {
        "matching_skills": sorted([s.title() for s in matching]),
        "missing_skills": sorted([s.title() for s in missing]),
        "match_percentage": match_pct,
        "jd_skills_found": len(jd_skills),
    }

    logger.info(
        f"🧠 Skill gap: {len(matching)}/{len(jd_skills)} skills match "
        f"({match_pct}%)"
    )
    return result


def analyze_with_ai(
    resume_skills: list[str], jd_text: str
) -> Optional[dict]:
    """
    Use Gemini AI for deeper skill gap analysis (free tier).

    Args:
        resume_skills: List of candidate skills
        jd_text: Job description text

    Returns:
        AI-generated analysis dict or None if API unavailable
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        logger.warning("GEMINI_API_KEY not set — skipping AI analysis")
        return None

    try:
        import google.generativeai as genai
        import json

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")

        prompt = SKILL_GAP_PROMPT.format(
            candidate_skills=", ".join(resume_skills),
            job_description=jd_text[:2000],
        )

        response = model.generate_content(prompt)
        # Try to parse JSON from response
        text = response.text.strip()
        # Extract JSON if wrapped in markdown code block
        json_match = re.search(r"```json?\s*(.*?)\s*```", text, re.DOTALL)
        if json_match:
            text = json_match.group(1)

        result = json.loads(text)
        logger.info("🤖 AI skill analysis complete")
        return result

    except Exception as e:
        logger.error(f"AI skill analysis failed: {e}")
        return None