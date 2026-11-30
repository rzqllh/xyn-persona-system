# Isolate the cause

1. Establish the observed and expected output. Capture revision, runtime, configuration, seed, inputs, frequency and the nearest valid comparison. Take the smallest redacted excerpt that preserves the signal. Preserve chronology for concurrent or time-sensitive failures.
2. Create a detector that fails for the reported reason at the narrowest seam that reaches it. Check a positive control and a passing case to distinguish the bug from a broken test harness. For timing bugs use a controllable clock, explicitly ordered events or repeat counts with a fixed seed. Record how often the symptom appears and what remains uncontrolled.
3. Trace the input through boundary parsing, state ownership, updates and output. Compare last known good and first bad revisions, known good and failing inputs, or environments with one deliberate difference. Use an evidence table with hypothesis, predicted observation, a discriminating probe, and actual result. Start with a probe that can rule out multiple explanations cheaply.
4. Instrument the seam with permitted local, redacted probes. Track invariant values across transitions and add correlation IDs where ordering matters. Remove temporary probes during cleanup. If a probe changes the timing, record that observation and choose an independent signal such as a barrier, preserved event stream or deterministic replay.
5. Confirm a cause by relating the mechanism to the detector and observing the predicted change when the suspected condition is isolated. If reproduction is unavailable, report the observations, remaining hypotheses and the smallest safe additional evidence needed. For shared or irreversible state, obtain the authorized reproduction environment before attempting the check.
6. When a fix is authorized, correct the smallest causal boundary. Run the same detector before and after when the baseline can be safely reproduced, then exercise a neighboring valid case and the affected integration. Record exact commands, revision, exit status and outputs. Send the reproduction and result to Rinne.

## Delivery record

- Symptom, expected behavior, revision and data requirements.
- Smallest reproducer and passing control.
- Leading and rejected hypotheses with observed evidence.
- Cause and invariant restored, or a bounded unresolved question.
- Patch scope, baseline and changed-run results, plus untested conditions.
