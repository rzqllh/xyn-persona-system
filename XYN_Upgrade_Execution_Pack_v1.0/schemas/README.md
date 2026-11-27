# Proposed conceptual schemas — not migrations

`world_event.schema.json`, `social_intent.schema.json`, `subjective_memory.schema.json`, and `personality_evolution.schema.json` express the minimum states and constraints for implementation review. They are **examples**, not automatically writable production database schemas. Do not copy into runtime until modeled against actual repo and approved.

Data sensitivity must be enforced using field provenance and trusted callers, not accepting model-supplied `classification` assertions at face value. Event IDs are unique, world state versions prevent stale commits, visibility limits which persona can see content.
