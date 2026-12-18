"""Issue #4 synthetic event-log contract checker; NOT the private runtime."""
from typing import Any


def check_trace(trace: dict[str, Any]) -> None:
    """Raise AssertionError if a recorded one-credit nested-call trace violates the contract.

    This checks claimed events only; it cannot independently attest to execution,
    durability, process-tree resource enforcement or missing side effects.
    """
    assert type(trace) is dict
    balance = trace.get("initial_credits")
    assert type(balance) is int and balance >= 0
    events = trace.get("events")
    assert type(events) is list and events
    authorized = set()
    denied = set()
    cancelled = False
    for index, event in enumerate(events):
        assert type(event) is dict, f"invalid event {index}"
        kind = event.get("type")
        assert kind in ("authorize_execute", "deny_before_execution", "restart", "cancel"), kind
        assert type(event.get("balance_before")) is int
        assert type(event.get("balance_after")) is int
        assert event["balance_before"] == balance, f"balance discontinuity at {index}"
        assert event["balance_after"] >= 0, f"negative credit at {index}"
        if kind == "authorize_execute":
            op = event.get("operation")
            assert type(op) is str and op and op not in authorized, "invalid/duplicate operation"
            assert not cancelled, "operation after cancellation"
            assert balance >= 1, "unauthorized operation executed"
            assert event["balance_after"] == balance - 1, "missing debit"
            assert event.get("execution_count") == 1, "execution count must be exactly one"
            authorized.add(op)
        elif kind == "deny_before_execution":
            op = event.get("operation")
            assert type(op) is str and op and op not in authorized
            assert op not in denied, "duplicate denied operation"
            assert balance == 0 or cancelled, "denial unexplained by budget/cancel"
            assert event["balance_after"] == balance, "denial changed credit balance"
            assert event.get("execution_count") == 0, "denied operation executed"
            denied.add(op)
        elif kind == "restart":
            assert event["balance_after"] == balance, "restart reset credits"
            assert event.get("ledger_restored") is True, "restart lacks persisted-ledger evidence flag"
        else:
            assert event["balance_after"] == balance, "cancel changed credits"
            cancelled = True
        balance = event["balance_after"]
    assert trace.get("final_credits") == balance
    assert authorized and denied, "must contain authorized and denied calls"
    assert trace.get("fixture") == "one-credit-two-nested-registered-ops"


def canonical_example() -> dict[str, Any]:
    return {
        "fixture": "one-credit-two-nested-registered-ops",
        "initial_credits": 1,
        "events": [
            {"type": "authorize_execute", "operation": "op-A", "balance_before": 1,
             "balance_after": 0, "execution_count": 1},
            {"type": "deny_before_execution", "operation": "op-B", "balance_before": 0,
             "balance_after": 0, "execution_count": 0},
            {"type": "restart", "balance_before": 0, "balance_after": 0,
             "ledger_restored": True},
            {"type": "deny_before_execution", "operation": "op-B-after-restart",
             "balance_before": 0, "balance_after": 0, "execution_count": 0},
            {"type": "cancel", "balance_before": 0, "balance_after": 0},
        ],
        "final_credits": 0,
    }
