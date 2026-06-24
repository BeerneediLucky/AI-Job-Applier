"""
📝 Cover Letter Generator — AI-powered personalized cover letters.
Uses Google Gemini API (free tier — 15 RPM, no credit card needed).
"""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

from config.prompts import COVER_LETTER_PROMPT, STYLES
from utils.logger import setup_logger

logger = setup_logger("cover_letter")

load_dotenv()


class CoverLetterGenerator:
    """Generates personalized cover letters using Google Gemini."""

    def __init__(self):
        """Initialize the Gemini client."""
        self.api_key = os.getenv("GEMINI_API_KEY")
        self._model = None
        self.output_dir = Path("cover_letters")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    @property
    def model(self):
        """Lazy-load the Gemini model."""
        if self._model is None:
            if not self.api_key:
                raise ValueError(
                    "GEMINI_API_KEY not found in .env file. "
                    "Get a free key at https://ai.google.dev/"
                )
            try:
                import google.generativeai as genai

                genai.configure(api_key=self.api_key)
                self._model = genai.GenerativeModel("gemini-1.5-flash")
                logger.info("✅ Gemini model initialized")
            except ImportError:
                logger.error(
                    "google-generativeai not installed. "
                    "Run: pip install google-generativeai"
                )
                raise
        return self._model

    def generate_cover_letter(
        self,
        resume_text: str,
        job_description: str,
        company_name: str = "",
        job_title: str = "",
        style: str = "formal",
    ) -> str:
        """
        Generate a personalized cover letter.

        Args:
            resume_text: Full text of the candidate's resume
            job_description: Full text of the job description
            company_name: Name of the company
            job_title: Title of the job position
            style: Writing style — 'formal', 'creative', or 'technical'

        Returns:
            Generated cover letter text
        """
        style_description = STYLES.get(style, STYLES["formal"])

        prompt = COVER_LETTER_PROMPT.format(
            style=style_description,
            resume_text=resume_text[:3000],  # Limit to avoid token overflow
            job_title=job_title,
            company_name=company_name,
            job_description=job_description[:2000],
        )

        try:
            response = self.model.generate_content(prompt)
            letter = response.text.strip()
            logger.info(f"📝 Generated {style} cover letter ({len(letter)} chars)")
            return letter
        except Exception as e:
            logger.error(f"Failed to generate cover letter: {e}")
            return f"[Error generating cover letter: {e}]"

    def save_cover_letter(self, content: str, job_id: int) -> str:
        """
        Save a cover letter to file.

        Args:
            content: Cover letter text content
            job_id: Associated job ID for naming

        Returns:
            Path to the saved file
        """
        filename = f"cover_letter_job_{job_id}.txt"
        filepath = self.output_dir / filename

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        logger.info(f"💾 Saved cover letter: {filepath}")
        return str(filepath)