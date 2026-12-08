# scripts

- `baseline_dev.py`: development-slice run on the train file only (80/20, seed 0); wrote results/baseline-dev.json and results/baseline-dev-balanced.json.
- `run_evaluation.py`: the sealed evaluation on the test file; writes results/evaluation/ and refuses to overwrite it.
- `discordant_amend1.py`: AMENDMENT-1, counts tweets where the two arms disagree; wrote results/evaluation-amend1/.
- `rerun_clean.py`: clean rerun into a new directory, compared field by field with primary.json within 1e-9.

Run each with environment/.venv/bin/python.
