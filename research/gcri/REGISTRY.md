# GCRI 2.2 — registry foundation

SQLite stores experiment definitions, content-addressed evidence, run metadata and observation links separately. Identical receipts are idempotent; different runs may reference identical evidence. Different environments or source fingerprints produce distinct evidence, not automatically independent replication. Negative results remain quarantined. Coverage counts observed input/reference combinations, not fraction of a complete parameter space.

Local use: python research/gcri/registry.py --db registry.sqlite --receipt expanded.json --report report.json

The database persists when its file is retained. CI acceptance artifacts are temporary, not permanent cloud storage. No external repository or credentials are configured. Create a dedicated data repository and authorize narrowly scoped publication before enabling synchronization. Do not commit arbitrary uploaded receipts or third-party data. The ingestion interface is for trusted local workflow outputs; hashes are identifiers, not authentication. Limits: 8 MB receipt, 2000 records per receipt, 1000 runs per database; archive before limit. No hard aggregate disk quota. No scheduled publication or automatic knowledge promotion.
