"""Tests for the resume matcher module."""

import unittest


class TestResumeMatcher(unittest.TestCase):
    """Test cases for resume matching functionality."""

    def test_empty_resume(self):
        """Test that empty resume returns 0 score."""
        from ai.resume_matcher import ResumeMatcher

        matcher = ResumeMatcher()
        score = matcher.compute_match_score("", "Software Engineer needed")
        self.assertEqual(score, 0.0)

    def test_empty_job_description(self):
        """Test that empty JD returns 0 score."""
        from ai.resume_matcher import ResumeMatcher

        matcher = ResumeMatcher()
        score = matcher.compute_match_score("Python developer with 3 years experience", "")
        self.assertEqual(score, 0.0)

    def test_score_range(self):
        """Test that score is between 0 and 1."""
        from ai.resume_matcher import ResumeMatcher

        matcher = ResumeMatcher()
        score = matcher.compute_match_score(
            "Python machine learning engineer with tensorflow experience",
            "Looking for ML engineer with Python and TensorFlow skills",
        )
        self.assertGreaterEqual(score, 0.0)
        self.assertLessEqual(score, 1.0)

    def test_high_similarity(self):
        """Test that similar texts get high score."""
        from ai.resume_matcher import ResumeMatcher

        matcher = ResumeMatcher()
        resume = "Senior Python developer with machine learning and deep learning expertise"
        jd = "We need a Python developer experienced in machine learning and deep learning"
        score = matcher.compute_match_score(resume, jd)
        self.assertGreater(score, 0.5)


if __name__ == "__main__":
    unittest.main()