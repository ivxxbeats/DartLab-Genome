"""Strict synthetic fixture checker; not evidence of private runtime execution."""
from typing import Any


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def check_trace(trace: dict[str, Any]) -> None:
    require(type(trace) is dict, "trace must be a dictionary")
    require(trace.get("fixture") == "one-credit-two-nested-registered-ops", "wrong fixture")
    require(type(trace.get("initial_credits")) is int and trace["initial_credits"] == 1, "exactly one credit required")
    events = trace.get("events")
    kinds = ["authorize_execute", "deny_before_execution", "restart", "deny_before_execution", "cancel"]
    require(type(events) is list and len(events) == len(kinds), "incomplete fixture")
    balance = 1
    operations = set()
    for event, kind in zip(events, kinds):
        require(type(event) is dict and event.get("type") == kind, "unexpected event")
        require(type(event.get("balance_before")) is int and event["balance_before"] == balance, "balance discontinuity")
        expected = balance - 1 if kind == "authorize_execute" else balance
        require(type(event.get("balance_after")) is int and event["balance_after"] == expected and expected >= 0, "incorrect debit")
        if kind in ("authorize_execute", "deny_before_execution"):
            op = event.get("operation")
            require(type(op) is str and bool(op) and op not in operations, "invalid operation identity")
            operations.add(op)
            count = 1 if kind == "authorize_execute" else 0
            require(type(event.get("execution_count")) is int and event["execution_count"] == count, "incorrect execution count")
        if kind == "restart":
            require(event.get("ledger_restored") is True, "missing restoration flag")
        balance = expected
    require(type(trace.get("final_credits")) is int and trace["final_credits"] == balance, "incorrect final balance")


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
