# Worked cleanup

A console app has two equivalent private normalization functions and an apparently unused handler named `process_legacy`. A package entry-point fixture maps `xyn-legacy` directly to that handler. Both normalization callers share empty and nonempty input semantics, but one caller handles failed normalization separately.

The handler stays because the package metadata is an observed caller. Keep its legacy error behavior. Move the shared normalization invariant into the existing internal normalizer while preserving each caller's failure branch. Baseline and candidate checks should cover a normal input, an empty input, invalid input for both callers, and invocation through `xyn-legacy` in a clean package installation. Keep the small consolidation reversible as one diff. The scenario describes the evaluation expectations and supplies no executed result.
