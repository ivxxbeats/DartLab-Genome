import unittest
from numerical_audit import exact_sum_audit, product_audit, sample_warning

class NumericalAuditTests(unittest.TestCase):
    def test_cancellation(self):
        r=exact_sum_audit([1e16,1.0,-1e16])
        self.assertEqual(r["exact_binary_input_sum"],"1")
        self.assertEqual(r["naive"]["status"],"false_zero")
        self.assertEqual(r["compensated"]["status"],"exact")
    def test_underflow(self):
        self.assertEqual(product_audit(1e-300,1e-300)["status"],"underflow_to_zero")
    def test_overflow(self):
        self.assertEqual(product_audit(1e308,1e308)["status"],"overflow")
    def test_counts(self):
        self.assertEqual(sample_warning(2,10)["status"],"insufficient")
        self.assertEqual(sample_warning(10,10)["status"],"count_threshold_met")
    def test_invalid(self):
        with self.assertRaises(ValueError):
            exact_sum_audit([float("nan")])
