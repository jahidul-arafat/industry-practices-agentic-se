"""Tests for hello.py. Run: python3 -m unittest discover -s hello -v"""

import unittest

from hello import is_supported


class IsSupportedTest(unittest.TestCase):
    def test_old_version_is_rejected(self):
        self.assertFalse(is_supported((3, 9)))

    def test_minimum_version_is_accepted(self):
        self.assertTrue(is_supported((3, 10)))

    def test_newer_major_version_is_accepted(self):
        self.assertTrue(is_supported((4, 0)))


if __name__ == "__main__":
    unittest.main()
