"""Issue #2: public input contract, NOT validation of private Nash comparator."""
import unittest
from regret_matching import regret


class NashInputBoundary(unittest.TestCase):
    def test_adjacent_large_integers_rejected_before_float_conversion(self):
        a = 2**53
        b = a + 1
        self.assertGreater(b, a)  # Exact integer best-response oracle.
        for game in ([[a], [b]], [[b], [a]], [[-a], [-b]]):
            with self.subTest(game=game):
                with self.assertRaisesRegex(ValueError, "magnitude at most 1e9"):
                    regret(dict(payoffs=game, steps=2))

    def test_public_boundary_is_explicit(self):
        r = regret(dict(payoffs=[[1_000_000_000], [999_999_999]], steps=20))
        self.assertEqual(r["iterations"], 20)
        with self.assertRaises(ValueError):
            regret(dict(payoffs=[[1_000_000_001]], steps=1))


if __name__ == "__main__":
    unittest.main()
