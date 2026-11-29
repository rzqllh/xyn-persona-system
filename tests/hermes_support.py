"""Build a structured Hermes mock review using the artifact ID in its prompt."""
import json


def review_output(
    prompt: str,
    verdict: str = "PASS",
    rationale: str = "The submitted written analysis meets the bounded assignment.",
) -> str:
    evidence_line, = (line for line in prompt.splitlines() if line.startswith("ARTIFACT EVIDENCE ID: "))
    evidence_id = evidence_line.removeprefix("ARTIFACT EVIDENCE ID: ")
    return json.dumps({"verdict": verdict, "evidence_ids": [evidence_id], "rationale": rationale})
