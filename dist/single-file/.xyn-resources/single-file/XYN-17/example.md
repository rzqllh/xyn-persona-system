# Worked runbook

A team asks for a recovery runbook for the fictional Report CLI. The supplied interface declares `report export --source <path> --out <path>`, success with a nonempty output file, and failure `E_INPUT_MISSING` before output changes when the source path is absent.

## Export a verified copy

1. Start in the directory containing `weekly.json`. Choose a new output path such as `weekly-recovered.csv` to preserve any existing report.
2. Run `report export --source weekly.json --out weekly-recovered.csv`.
3. Confirm exit status 0 and that `weekly-recovered.csv` is nonempty before sharing it.
4. If the tool reports `E_INPUT_MISSING`, verify the working directory and source filename. Retry with the correct path. The interface says this failure leaves the output unchanged.

The reference interface supplies the command and expected behavior. The runbook is a fixture, so its command has no execution receipt. Rinne's independent check needs one valid source and one missing source, with a sentinel output in the failure case.
