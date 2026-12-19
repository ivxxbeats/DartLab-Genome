"""Fail-closed local evidence registry. Not an authenticated review service."""
from evidence import LAYERS, verify_record
from copy import deepcopy

class Registry:
    def __init__(self):
        self._records = {}
        self._parents = {}
        self._revoked = set()

    def add(self, envelope, parents=()):
        if not verify_record(envelope):
            raise ValueError("digest mismatch")
        key = envelope["sha256"]
        parents = tuple(parents)
        if key in self._records or key in parents or any(p not in self._records or p in self._revoked for p in parents):
            raise ValueError("duplicate, circular, missing or revoked dependency")
        if envelope["record"].get("status") != "quarantined":
            raise ValueError("only quarantined records admitted")
        self._records[key] = deepcopy(envelope)
        self._parents[key] = parents
        return key

    def revoke(self, key):
        if key not in self._records:
            raise KeyError(key)
        self._revoked.add(key)
        # Insertion order is topological because parents must already exist.
        for child, parents in self._parents.items():
            if any(p in self._revoked for p in parents):
                self._revoked.add(child)

    def status(self, key):
        if key not in self._records:
            raise KeyError(key)
        return "revoked" if key in self._revoked else "quarantined"

    def blockers(self, key):
        if self.status(key) == "revoked":
            return ["revoked"]
        checks = self._records[key]["record"].get("checks", {})
        return [layer for layer in LAYERS if checks.get(layer, {}).get("status") != "pass"] + ["authenticated_review_not_implemented"]
