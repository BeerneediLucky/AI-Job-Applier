"""Tests for portal scraper modules."""

import unittest


class TestBasePortal(unittest.TestCase):
    """Test cases for the base portal class."""

    def test_cannot_instantiate_base(self):
        """Test that BasePortal cannot be instantiated directly."""
        from portals.base_portal import BasePortal

        with self.assertRaises(TypeError):
            BasePortal("test")

    def test_linkedin_init(self):
        """Test LinkedIn portal initialization."""
        from portals.linkedin import LinkedInPortal

        portal = LinkedInPortal()
        self.assertEqual(portal.portal_name, "linkedin")
        self.assertFalse(portal.is_logged_in)

    def test_naukri_init(self):
        """Test Naukri portal initialization."""
        from portals.naukri import NaukriPortal

        portal = NaukriPortal()
        self.assertEqual(portal.portal_name, "naukri")
        self.assertFalse(portal.is_logged_in)

    def test_indeed_init(self):
        """Test Indeed portal initialization."""
        from portals.indeed import IndeedPortal

        portal = IndeedPortal()
        self.assertEqual(portal.portal_name, "indeed")
        self.assertFalse(portal.is_logged_in)


if __name__ == "__main__":
    unittest.main()