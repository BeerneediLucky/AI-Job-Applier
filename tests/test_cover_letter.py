"""Tests for the cover letter generator module."""

import unittest
from unittest.mock import patch, MagicMock


class TestCoverLetterGenerator(unittest.TestCase):
    """Test cases for cover letter generation."""

    def test_initialization(self):
        """Test that generator initializes correctly."""
        from ai.cover_letter import CoverLetterGenerator

        generator = CoverLetterGenerator()
        self.assertIsNotNone(generator)
        self.assertTrue(generator.output_dir.exists())

    def test_save_cover_letter(self):
        """Test saving a cover letter to file."""
        from ai.cover_letter import CoverLetterGenerator

        generator = CoverLetterGenerator()
        test_content = "This is a test cover letter."
        filepath = generator.save_cover_letter(test_content, job_id=999)
        self.assertTrue("999" in filepath)

        # Cleanup
        import os
        if os.path.exists(filepath):
            os.remove(filepath)


if __name__ == "__main__":
    unittest.main()