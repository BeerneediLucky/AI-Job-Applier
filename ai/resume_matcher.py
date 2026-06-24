"""
🎯 Resume Matcher — AI-powered resume-to-JD matching.
Uses Sentence-Transformers (free, runs locally on CPU).
"""

from typing import Optional

from utils.logger import setup_logger

logger = setup_logger("resume_matcher")


class ResumeMatcher:
    """Matches resumes to job descriptions using semantic similarity."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize the matcher with a Sentence-Transformer model.

        Args:
            model_name: HuggingFace model name (default: all-MiniLM-L6-v2, free & fast)
        """
        self.model_name = model_name
        self._model = None

    @property
    def model(self):
        """Lazy-load the model (only loads when first needed)."""
        if self._model is None:
            try:
                import os
                import ssl
                import requests

                # Workaround for corporate SSL certificate issues
                os.environ["CURL_CA_BUNDLE"] = ""
                os.environ["REQUESTS_CA_BUNDLE"] = ""
                os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"

                from sentence_transformers import SentenceTransformer

                logger.info(f"🔄 Loading model: {self.model_name}...")
                self._model = SentenceTransformer(self.model_name)
                logger.info("✅ Model loaded successfully")
            except ImportError:
                logger.error(
                    "sentence-transformers not installed. "
                    "Run: pip install sentence-transformers"
                )
                raise
        return self._model

    def compute_match_score(
        self, resume_text: str, job_description: str
    ) -> float:
        """
        Compute similarity score between resume and job description.

        Args:
            resume_text: Full text of the resume
            job_description: Full text of the job description

        Returns:
            Similarity score between 0.0 and 1.0
        """
        if not resume_text or not job_description:
            logger.warning("Empty resume or job description provided")
            return 0.0

        try:
            from sentence_transformers import util

            # Encode both texts
            resume_embedding = self.model.encode(
                resume_text, convert_to_tensor=True, show_progress_bar=False
            )
            jd_embedding = self.model.encode(
                job_description, convert_to_tensor=True, show_progress_bar=False
            )

            # Compute cosine similarity
            similarity = util.cos_sim(resume_embedding, jd_embedding)
            score = float(similarity[0][0])

            # Clamp between 0 and 1
            score = max(0.0, min(1.0, score))

            logger.debug(f"Match score: {score:.4f}")
            return score

        except Exception as e:
            logger.error(f"Failed to compute match score: {e}")
            return 0.0

    def rank_jobs(
        self, resume_text: str, jobs: list[dict], min_score: float = 0.7
    ) -> list[dict]:
        """
        Rank a list of jobs by match score.

        Args:
            resume_text: Full text of the resume
            jobs: List of job dicts with 'description' key
            min_score: Minimum score threshold (0.0-1.0)

        Returns:
            Sorted list of jobs with match_score added, filtered by min_score
        """
        ranked = []

        for job in jobs:
            description = job.get("description", "")
            score = self.compute_match_score(resume_text, description)
            job["match_score"] = round(score * 100, 2)

            if score >= min_score:
                ranked.append(job)

        ranked.sort(key=lambda x: x["match_score"], reverse=True)
        logger.info(
            f"🎯 Ranked {len(ranked)}/{len(jobs)} jobs above {min_score*100}% threshold"
        )
        return ranked