"""
🤖 AI Job Applier Bot — LLM Prompt Templates
All prompt templates for Gemini API interactions.
"""

# Cover letter generation styles
STYLES = {
    "formal": "formal and professional",
    "creative": "creative and engaging",
    "technical": "technical and detail-oriented",
}

COVER_LETTER_PROMPT = """
You are an expert career coach and professional cover letter writer.

Write a {style} cover letter for the following job application:

**Candidate Resume:**
{resume_text}

**Job Title:** {job_title}
**Company:** {company_name}
**Job Description:**
{job_description}

Instructions:
1. Keep it concise (250-350 words)
2. Highlight relevant skills and experience matching the job
3. Show enthusiasm for the company and role
4. Include a strong opening and closing paragraph
5. Use professional tone appropriate for the style
6. Do NOT fabricate experience — only use what's in the resume
7. Address it as "Dear Hiring Manager" unless specified otherwise

Write ONLY the cover letter text, no headers or metadata.
"""

RESUME_MATCH_PROMPT = """
You are an expert HR recruiter. Analyze how well the candidate's resume matches the job description.

**Resume:**
{resume_text}

**Job Description:**
{job_description}

Provide:
1. Match percentage (0-100%)
2. Matching skills (list)
3. Missing skills (list)
4. Recommendation (Apply / Maybe / Skip)
5. Brief explanation (2-3 sentences)

Format as JSON:
{{
    "match_percentage": <number>,
    "matching_skills": [...],
    "missing_skills": [...],
    "recommendation": "<Apply|Maybe|Skip>",
    "explanation": "<text>"
}}
"""

SKILL_GAP_PROMPT = """
You are a career advisor. Analyze the skill gap between the candidate and job requirements.

**Candidate Skills:**
{candidate_skills}

**Job Description:**
{job_description}

Provide:
1. Skills the candidate HAS that match the job
2. Skills the candidate is MISSING
3. Priority skills to learn (top 3)
4. Suggested learning resources (free only)

Format as JSON:
{{
    "matching_skills": [...],
    "missing_skills": [...],
    "priority_to_learn": [...],
    "free_resources": [
        {{"skill": "<name>", "resource": "<url>", "platform": "<name>"}}
    ]
}}
"""