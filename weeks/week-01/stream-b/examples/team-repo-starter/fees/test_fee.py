"""Tests for fee.py. Run: python3 -m unittest discover -s fees -v"""

import unittest

from fee import renewal_fee


class RenewalFeeTest(unittest.TestCase):
    def test_on_time_pays_base_fee(self):
        self.assertEqual(renewal_fee(1000, 0), 1000)

    def test_two_months_late_pays_20_percent_more(self):
        self.assertEqual(renewal_fee(1000, 2), 1200)

    def test_surcharge_is_capped_at_50_percent(self):
        self.assertEqual(renewal_fee(1000, 9), 1500)

    def test_negative_months_is_an_error(self):
        with self.assertRaises(ValueError):
            renewal_fee(1000, -1)


if __name__ == "__main__":
    unittest.main()
