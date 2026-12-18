"""Only tests a synthetic trace CHECKER. It is not an execution-budget audit."""
import copy
import unittest

from bounded_trace import canonical_example, check_trace


class BoundedTraceContract(unittest.TestCase):
    def test_canonical_trace_accepted(self):
        check_trace(canonical_example())

    def test_negative_or_double_spend_denied(self):
        t = canonical_example()
        t["events"][1] = {"type": "authorize_execute", "operation": "op-B",
                          "balance_before": 0, "balance_after": -1, "execution_count": 1}
        with self.assertRaises(AssertionError):
            check_trace(t)

    def test_denied_operation_must_not_execute(self):
        t = canonical_example()
        t["events"][1]["execution_count"] = 1
        with self.assertRaises(AssertionError):
            check_trace(t)

    def test_restart_must_not_refill_balance(self):
        t = canonical_example()
        t["events"][2]["balance_after"] = 1
        with self.assertRaises(AssertionError):
            check_trace(t)

    def test_restart_must_record_ledger_restore(self):
        t = canonical_example()
        t["events"][2]["ledger_restored"] = False
        with self.assertRaises(AssertionError):
            check_trace(t)

    def test_cancellation_disallows_execution(self):
        t = canonical_example()
        t["events"].append({"type": "authorize_execute", "operation": "op-C",
                            "balance_before": 0, "balance_after": 0, "execution_count": 1})
        with self.assertRaises(AssertionError):
            check_trace(t)

    def test_missing_denial_not_accepted(self):
        t = canonical_example()
        t["events"] = t["events"][:1]
        t["final_credits"] = 0
        with self.assertRaises(AssertionError):
            check_trace(t)

    def test_no_credit_restoration_with_wrong_final(self):
        t = canonical_example()
        t["final_credits"] = 1
        with self.assertRaises(AssertionError):
            check_trace(t)


    def test_incomplete_fixture(self):
        for index in range(5):
            t = canonical_example()
            del t["events"][index]
            with self.subTest(index=index), self.assertRaises(AssertionError):
                check_trace(t)

    def test_wrong_initial_budget(self):
        for value in (0, 2, True, 1.0):
            t = canonical_example()
            t["initial_credits"] = value
            with self.subTest(value=value), self.assertRaises(AssertionError):
                check_trace(t)

    def test_boolean_execution_count(self):
        t = canonical_example()
        t["events"][0]["execution_count"] = True
        with self.assertRaises(AssertionError):
            check_trace(t)

    def test_duplicate_operation(self):
        t = canonical_example()
        t["events"][3]["operation"] = t["events"][1]["operation"]
        with self.assertRaises(AssertionError):
            check_trace(t)

    def test_reordered_events(self):
        t = canonical_example()
        t["events"][1], t["events"][2] = t["events"][2], t["events"][1]
        with self.assertRaises(AssertionError):
            check_trace(t)


if __name__ == "__main__":
    unittest.main()
