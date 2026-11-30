# Read the local Fuyuka competency

Author-side response to the [runbook task](evaluation-input.md).

Open a terminal at the XYN checkout root, the directory containing `xyn/` and `personas/`. Use the project's Python interpreter. From that directory, read the entry and then open its evidence procedure.

```text
python -B -m xyn competency XYN-03
python -B -m xyn competency XYN-03 evidence.md
```

The first command prints the Fuyuka entrypoint with heading `Evidence-based research`. The second prints `Collect and assess evidence`. Use the relative resource names from the entrypoint. If an exact resource name is absent, check spelling and casing against the entry. If the CLI module itself cannot load, confirm you are at the checkout root with its `xyn` package present.

Observed locally on the active `portable/v3` working copy with Python 3.15.2. Both commands returned exit 0 and printed those headings. `python -B -m xyn competency XYN-03 evidence-missing.md` returned exit 1 with `xyn: Competency resource not found: XYN-03/evidence-missing.md`. The runbook covers source resource loading. Persona inference, host installation and connectivity were outside the test.
