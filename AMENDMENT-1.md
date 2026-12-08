# AMENDMENT-1

Date: 2026-12-06, written after the sealed run in results/evaluation/ finished.

## What changed

The analysis plan sets a discordant-pair floor: at least 30 test tweets on which the two arms predict differently, else the result is inconclusive. The sealed runner (scripts/run_evaluation.py) does not write per-tweet predictions or this count, so the floor could not be checked from its output.

## Correction

A new script, scripts/discordant_amend1.py, refits the same two sealed arms (same src/arsarcasm.py, same data hashes, deterministic liblinear) and writes only the discordant count to a new run directory, results/evaluation-amend1/. It checks the seal and the input hashes and refuses to overwrite. No sealed file is edited, and results/evaluation/primary.json stays as first written. The count does not change any number in primary.json.
