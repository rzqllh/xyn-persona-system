# Provenance

- Matt Pocock Skills, `mattpocock/skills` at `5863806dd4e15c63174bee4e7515a4256792ecfa`, MIT. Snapshotted `skills/engineering/diagnosing-bugs/SKILL.md` contributes a repeatable feedback loop, redaction and comparison probes.
- Superpowers, `obra/superpowers` at `22f0b463e7a5e579904dd6211a520321035526f7`, MIT. The Mayu competency tree snapshots `systematic-debugging/SKILL.md` and its referenced support files under `upstream/skills/systematic-debugging/`, which inform root-cause isolation. `verification-before-completion/SKILL.md` is present in the central `upstream/skills/` library, but is not copied into this persona's competency tree. Mayu's completion checks are expressed in the XYN-authored `WORKFLOW.md`.
- Caveman, `JuliusBrussee/caveman` at `a192894723a8f47e7f504c7b5041967ff1f18e55`. The local snapshot contains `investigate-first/SKILL.md` and `agents/openai.yaml`; its Apache-2.0 license, retained MIT license, licensing note, and notice are included under `upstream/licenses/caveman/`. The bundled XYN workflow uses evidence-ranked, falsifiable hypotheses. Upstream metadata and the root upstream library retain the source revision and hashes.

The procedure and evaluation materials are XYN-authored. The central upstream manifest tracks development reference bytes and legal material. Competency use only requires local XYN resources and the task inputs or runtime tools described by the procedure.

## Portable runtime selection

The portable generator retains the root `upstream/` tree for maintenance and copies only the upstream method files explicitly routed by this competency, their linked Markdown references within the same skill, and the source license attribution. These selected resources are byte-identical to the central snapshot. The remaining competency-local upstream tree is maintenance provenance and is not bundled.
