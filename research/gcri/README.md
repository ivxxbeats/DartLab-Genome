# GCRI pilot — continuous research infrastructure

Repository-development pilot for the six public methods. Manual dispatch initially; hourly schedule is gated by repository variable GCRI_ENABLED=true. No external data downloads or trusted knowledge promotion. Outputs are temporary GitHub Actions artifacts, not a permanent data repository.

Each run executes a fixed, bounded synthetic regression sweep, records exact revision, inputs, outputs, reference checks and failures. Repeated identical runs are regression evidence, not new discoveries. No LLM required. Review runner usage policies before enabling recurring jobs; move larger research campaigns to dedicated infrastructure.

Acquisition: sources.json is an approval queue, not permission to retrieve or redistribute. Review exact dataset terms, attribution, redistribution, API limits, provenance, schema and retention before enabling any connector. Keep raw empirical data separate from synthetic results. Unknown rights block acquisition. Future persistent repository publication requires explicit destination and scoped credentials; do not auto-promote candidates.

Run locally: python research/gcri/sweep.py --output receipt.json
