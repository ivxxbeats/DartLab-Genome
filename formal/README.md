# Public Lean proof replay — issue #5

This directory isolates the **newly authored illustrative identity** in [preview/VERIFICATION.md](../preview/VERIFICATION.md). It is NOT the original private platform-generated proof receipt and does NOT establish the probabilistic assumptions behind the expected-edge-count formula, novelty, or independent scientific validation.

## Pinned toolchain and dependency

- `lean-toolchain`: `leanprover/lean4:v4.19.0`
- `lakefile.toml`: Mathlib `v4.19.0` (release tag)
- The GitHub Actions receipt also records the **resolved Mathlib Git commit** for exact dependency identification.

With elan, Lake, Git and access to Mathlib's cache installed, run from **this directory**:

```sh
lake update
lake exe cache get
lean --version
lake --version
git -C .lake/packages/mathlib rev-parse HEAD
sha256sum GraphSecondDifference.lean
lake env lean GraphSecondDifference.lean
```

Expect `#print axioms graph_second_difference` to print the axiom report when the compilation succeeds. Preserve the exact standard output, error output and exit status, including failures; do not interpret `ring` as an empirical model proof.

## Public CI

[Public Lean kernel replay](../.github/workflows/lean-replay.yml) runs the same proof via pinned Lean/Mathlib, records toolchain and dependency details, SHA-256 source fingerprint, compiler output and exit status, and attaches the receipt to the workflow run. **Until the workflow succeeds, proof compilation remains unverified.** The GitHub Actions runner is a public CI environment, not a special isolated, independently attested verifier.

The private original platform proof and its actual signed/hashed receipt require separate rights and artifact clearance, and are deliberately excluded.
