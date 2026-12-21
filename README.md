# DartLab Genome

**Computational-first autonomous scientific research — upcoming open-source beta.**

Genome is a local-first research platform under development, combining specialized computational engines, mathematical verification, simulation, empirical analysis and persistent scientific knowledge. Language models are optional enhancements rather than mandatory foundations.

**Follow development:** [Product vision, upcoming scope and daily development journal](DEV_JOURNAL.md).

## Development snapshot

The internal XIV-E checkpoint reports 156 registered engine identities and 16 dedicated research laboratories (including forecasting). These are internal development results, not an independent accreditation or a public software release.

- [Daily development journal](DEV_JOURNAL.md)
- [Mathematical verification pipeline](preview/VERIFICATION.md)
- [Bounded autonomous experimentation](preview/BOUNDED-AUTONOMY.md)
- [Open reproducibility challenges](https://github.com/ivxxbeats/DartLab-Genome/issues)
- [Architecture](preview/ARCHITECTURE.md)
- [Laboratories and engine capabilities](preview/LABORATORIES.md)
- [Scientific integrity and objective safeguards](preview/SCIENTIFIC-INTEGRITY.md)
- [Development roadmap](preview/ROADMAP.md)
- [Scientific benchmarks](benchmarks/README.md)
- [Research progress](preview/DEVELOPMENT-XIV.md)
- [Beta participation and contributions](preview/CONTRIBUTING.md)
- [Known limitations](preview/LIMITATIONS.md)

## Technical implementation

**Mathematical verification:** Genome uses Lean 4 (the documented local toolchain is Lean 4.19.0) and a pinned, source-built subset of Mathlib v4.19.0. Bounded mathematical goals are translated into typed Lean statements, candidate tactics are tried, and successful candidates are compiled and checked by the Lean kernel. Proof receipts retain statement and source hashes, toolchain information and axiom reports. Numerical searches and solver results are distinguished from formal proofs. Coq and Isabelle are not claimed as implemented backends.

**Research laboratories (16):** Game Theory; AI Behaviour; Decentralized Networks; Mathematical Discovery; Artificial Life; Ecology; Aviation; Flight Dynamics; Airline Economics; Epidemiology; Queueing Systems; Orbital Mechanics; DeFi Mechanisms; Geopolitics; Energy and Supply Chains; Forecasting & Predictive Intelligence. The forecasting service reuses shared engines; the checkpoint does not add new engine identities.

**Persistent scientific knowledge:** The shared knowledge service uses SQLite with revisioned JSON records, explicit graph edges and SQLite FTS5 text retrieval. Records carry stable IDs, content digests, provenance, license restrictions, assumptions, applicability, uncertainty, verification status and engine associations. Dependency and conflict edges connect specific revisions. Staged inputs and review decisions are retained separately. Changes can invalidate dependent records; generated candidates are quarantined pending verification and approval. This is not an RDF or vector-database requirement.

**First engine preview:** [Six computational engine specifications](preview/ENGINE-PREVIEW.md), covering strategic learning, distributed consensus, graph search, connectivity, queueing and causal identification. Executable distribution is subject to artifact-level review.

## Upcoming beta

The initial beta targets reproducible computational research, bounded autonomous experimentation, formal mathematics, forecasting and historical evidence, with full engine optimization and agent–simulator integration as release gates. Weekly development updates are planned after launch.

This preview is documentation only. The complete engine is not yet distributed here. Apache 2.0 is the intended software license, subject to clearance of distributed components and separate third-party terms.

Researchers and developers are invited to follow the project and propose research questions, reproducibility challenges and independent benchmarks.
